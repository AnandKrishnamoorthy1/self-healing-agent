import sqlite3

# setup_db.py
conn = sqlite3.connect("inventory.db")
cursor = conn.cursor()

# Create a sample table
cursor.execute("""
CREATE TABLE IF NOT EXISTS inventory (
    id INTEGER PRIMARY KEY,
    product_name TEXT,
    category TEXT,
    price REAL,
    stock_count INTEGER
)
""")

# Insert dummy data
sample_data = [
    (1, 'MacBook Pro', 'Electronics', 1999.99, 15),
    (2, 'Ergonomic Chair', 'Furniture', 299.50, 40),
    (3, 'Sony WH-1000XM5', 'Electronics', 349.99, 25),
    (4, 'Coffee Table', 'Furniture', 150.00, 10)
]

cursor.executemany("INSERT OR IGNORE INTO inventory VALUES (?,?,?,?,?)", sample_data)
conn.commit()
conn.close()
print("✅ Database created: inventory.db")