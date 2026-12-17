"""All SQL for the inventory and its movement ledger lives here."""
import os
import psycopg
from psycopg.rows import dict_row


def connect():
    return psycopg.connect(host=os.getenv("DB_HOST", "db"),
                           port=os.getenv("DB_PORT", "5432"),
                           user="postgres", dbname="postgres",
                           password=os.environ["POSTGRES_PASSWORD"],
                           connect_timeout=4, row_factory=dict_row)


class InventoryRepository:
    def __init__(self, connection):
        self.db = connection

    def initialize(self):
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS items(
              id serial PRIMARY KEY, name varchar(70) NOT NULL,
              category varchar(30) NOT NULL, minimum integer NOT NULL CHECK(minimum>=0),
              quantity integer NOT NULL CHECK(quantity BETWEEN 0 AND 999999));
            CREATE UNIQUE INDEX IF NOT EXISTS item_name ON items(lower(name));
            CREATE TABLE IF NOT EXISTS movements(
              id serial PRIMARY KEY, item_id integer REFERENCES items ON DELETE SET NULL,
              label text NOT NULL, action text NOT NULL, delta integer NOT NULL,
              balance integer NOT NULL, created timestamptz DEFAULT now());
        """)

    def items(self):
        return self.db.execute("SELECT * FROM items ORDER BY lower(name)").fetchall()

    def history(self):
        return self.db.execute("""
            SELECT *, to_char(created AT TIME ZONE 'Asia/Manila',
            'DD Mon YYYY · HH24:MI') AS stamp FROM movements ORDER BY id DESC
        """).fetchall()

    def record(self, item, action, delta):
        self.db.execute("""
            INSERT INTO movements(item_id,label,action,delta,balance)
            VALUES (%s,%s,%s,%s,%s)
        """, (item['id'], item['name'], action, delta, item['quantity']))

    def create(self, name, category, minimum, quantity):
        item = self.db.execute("""
            INSERT INTO items(name,category,minimum,quantity)
            VALUES (%s,%s,%s,%s) RETURNING *
        """, (name, category, minimum, quantity)).fetchone()
        self.record(item, 'Opening', quantity)

    def update(self, key, name, category, minimum):
        return self.db.execute("""
            UPDATE items SET name=%s,category=%s,minimum=%s WHERE id=%s
        """, (name, category, minimum, key)).rowcount

    def adjust(self, key, delta):
        item = self.db.execute("""
            UPDATE items SET quantity = quantity + %s
            WHERE id = %s AND quantity + %s BETWEEN 0 AND 999999
            RETURNING *
        """, (delta, key, delta)).fetchone()
        if not item:
            return False
        self.record(item, 'Received' if delta > 0 else 'Issued', delta)
        return True

    def delete(self, key):
        return self.db.execute("DELETE FROM items WHERE id=%s AND quantity=0",
                               (key,)).rowcount


if __name__ == "__main__":
    with connect() as db:
        InventoryRepository(db).initialize()
