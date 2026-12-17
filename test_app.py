import unittest
from uuid import uuid4
from app import app
from repository import connect, InventoryRepository


class InventoryTest(unittest.TestCase):
    def test_workflow(self):
        client = app.test_client()
        name = 'Check-' + uuid4().hex[:8]
        fields = dict(name=name, category='Other', minimum=1, quantity=2)
        self.assertEqual(client.post('/create', data=fields).status_code, 303)
        self.assertIn(name.encode(), client.get('/').data)
        self.assertEqual(client.post('/create', data=fields).status_code, 400)
        with connect() as db:
            key = next(i['id'] for i in InventoryRepository(db).items() if i['name'] == name)
        for action, units, expected in [('delete',1,400), ('issue',3,400),
                                        ('receive',0,400), ('receive',2,303), ('issue',4,303)]:
            response = client.post('/'+action, data=dict(id=key, units=units))
            self.assertEqual(response.status_code, expected)
        fields.update(id=key, name=name+' edited')
        self.assertEqual(client.post('/edit', data=fields).status_code, 303)
        self.assertIn(fields['name'].encode(), client.get('/').data)
        self.assertEqual(client.post('/delete', data=dict(id=key)).status_code, 303)
        self.assertNotIn(name.encode(), client.get('/').data)
        self.assertIn(name.encode(), client.get('/?history=1').data)
