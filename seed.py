from repository import connect, InventoryRepository

with connect() as db:
    repo = InventoryRepository(db)
    if repo.items() or repo.history():
        print('Sample data skipped. Ledger already in use.')
    else:
        for row in [('HDMI cable', 'Electronics', 5, 13),
                    ('A4 copy paper', 'Stationery', 10, 6),
                    ('Safety goggles', 'Lab supplies', 8, 25),
                    ('USB-C adapter', 'Electronics', 4, 0),
                    ('Folding chair', 'Furniture', 5, 32),
                    ('Whiteboard marker', 'Stationery', 12, 41)]:
            repo.create(*row)
