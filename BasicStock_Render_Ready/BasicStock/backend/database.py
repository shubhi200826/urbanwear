import os, sqlite3
from pathlib import Path
DB_PATH = os.getenv("DB_PATH", str(Path(__file__).with_name("basicstock.db")))

def get_db():
    db=sqlite3.connect(DB_PATH)
    db.row_factory=sqlite3.Row
    return db

def init_db():
    db=get_db()
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      username TEXT UNIQUE NOT NULL,
      password_hash TEXT NOT NULL,
      role TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS products(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL, sku TEXT, category TEXT,
      price REAL NOT NULL DEFAULT 0, stock INTEGER NOT NULL DEFAULT 0
    );
    """)
    from werkzeug.security import generate_password_hash
    users=[("admin","admin123","Admin"),("manager","manager123","Inventory Manager"),("analyst","analyst123","Analyst")]
    for username,password,role in users:
        db.execute("INSERT OR IGNORE INTO users(username,password_hash,role) VALUES(?,?,?)",
                   (username,generate_password_hash(password),role))
    count=db.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count==0:
        sample=[
          ("Classic Tee","UW-TEE-001","Tops",799,24),
          ("Denim Jacket","UW-JKT-002","Outerwear",2499,3),
          ("Everyday Hoodie","UW-HOOD-003","Winterwear",1599,12),
          ("Straight Fit Jeans","UW-JNS-004","Bottomwear",1899,4),
          ("Cotton Shirt","UW-SHT-005","Tops",1199,18)]
        db.executemany("INSERT INTO products(name,sku,category,price,stock) VALUES(?,?,?,?,?)",sample)
    db.commit(); db.close()
