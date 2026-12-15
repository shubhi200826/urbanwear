import os, csv, io, secrets
from functools import wraps
from flask import Flask, request, jsonify, session, send_file, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from .database import init_db, get_db
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__, static_folder="../frontend", static_url_path="")
app.secret_key = os.getenv("SECRET_KEY", "change-this-development-secret")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.getenv("COOKIE_SECURE", "false").lower() == "true"

@app.get("/")
def home():
    return send_from_directory(app.static_folder, "index.html")
AGENT_API_KEY = os.getenv("AGENT_API_KEY", "demo-agent-key-change-me")

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            return jsonify({"error": "Login required"}), 401
        return fn(*args, **kwargs)
    return wrapper

def roles_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if "user" not in session:
                return jsonify({"error": "Login required"}), 401
            if session.get("role") not in roles:
                return jsonify({"error": "Permission denied"}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator

def agent_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        key = request.headers.get("X-Agent-Key", "")
        if not secrets.compare_digest(key, AGENT_API_KEY):
            return jsonify({"error": "Invalid agent API key"}), 401
        return fn(*args, **kwargs)
    return wrapper

@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "service": "BasicStock API"})

@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE username=?", (data.get("username",""),)).fetchone()
    db.close()
    if not user or not check_password_hash(user["password_hash"], data.get("password","")):
        return jsonify({"error": "Invalid username or password"}), 401
    session["user"], session["role"] = user["username"], user["role"]
    return jsonify({"username": user["username"], "role": user["role"]})

@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify({"message": "Logged out"})

@app.get("/api/me")
@login_required
def me():
    return jsonify({"username": session["user"], "role": session["role"]})

@app.get("/api/products")
@login_required
def products():
    db = get_db()
    rows = db.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

@app.post("/api/products")
@roles_required("Admin", "Inventory Manager")
def add_product():
    d = request.get_json(silent=True) or {}
    if not d.get("name"):
        return jsonify({"error":"Product name is required"}), 400
    try:
        price, stock = float(d.get("price", 0)), int(d.get("stock", 0))
        if price < 0 or stock < 0: raise ValueError()
    except (TypeError, ValueError):
        return jsonify({"error":"Price and stock must be non-negative numbers"}), 400
    db = get_db()
    cur = db.execute("INSERT INTO products(name,sku,category,price,stock) VALUES(?,?,?,?,?)",
        (d["name"], d.get("sku",""), d.get("category","General"), price, stock))
    db.commit()
    row = db.execute("SELECT * FROM products WHERE id=?", (cur.lastrowid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201

@app.put("/api/products/<int:pid>")
@roles_required("Admin", "Inventory Manager")
def update_product(pid):
    d = request.get_json(silent=True) or {}
    db = get_db()
    old = db.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
    if not old:
        db.close(); return jsonify({"error":"Product not found"}), 404
    name = d.get("name", old["name"])
    sku = d.get("sku", old["sku"])
    category = d.get("category", old["category"])
    try:
        price = float(d.get("price", old["price"]))
        stock = int(d.get("stock", old["stock"]))
        if price < 0 or stock < 0: raise ValueError()
    except (ValueError, TypeError):
        db.close(); return jsonify({"error":"Invalid price or stock"}), 400
    db.execute("UPDATE products SET name=?,sku=?,category=?,price=?,stock=? WHERE id=?",
               (name,sku,category,price,stock,pid))
    db.commit()
    row = db.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
    db.close()
    return jsonify(dict(row))

@app.delete("/api/products/<int:pid>")
@roles_required("Admin")
def delete_product(pid):
    db = get_db()
    cur = db.execute("DELETE FROM products WHERE id=?", (pid,))
    db.commit(); db.close()
    if not cur.rowcount: return jsonify({"error":"Product not found"}), 404
    return jsonify({"message":"Product deleted"})

@app.get("/api/dashboard")
@login_required
def dashboard():
    db = get_db()
    stats = db.execute("""SELECT COUNT(*) products, COALESCE(SUM(stock),0) units,
        COALESCE(SUM(price*stock),0) inventory_value,
        SUM(CASE WHEN stock < 5 THEN 1 ELSE 0 END) low_stock FROM products""").fetchone()
    db.close()
    return jsonify(dict(stats))

@app.post("/api/upload")
@roles_required("Admin", "Inventory Manager")
def upload_csv():
    f = request.files.get("file")
    if not f: return jsonify({"error":"Choose a CSV file"}), 400
    try:
        stream = io.StringIO(f.stream.read().decode("utf-8-sig"))
        reader = csv.DictReader(stream)
        required = {"name","sku","category","price","stock"}
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            return jsonify({"error":"CSV columns required: name, sku, category, price, stock"}), 400
        rows = []
        for r in reader:
            price, stock = float(r["price"]), int(r["stock"])
            if price < 0 or stock < 0 or not r["name"].strip(): raise ValueError()
            rows.append((r["name"],r["sku"],r["category"],price,stock))
        db = get_db()
        db.executemany("INSERT INTO products(name,sku,category,price,stock) VALUES(?,?,?,?,?)", rows)
        db.commit(); db.close()
        return jsonify({"message":f"Imported {len(rows)} products"})
    except Exception as e:
        return jsonify({"error":f"Could not import CSV: {str(e)}"}), 400

@app.get("/api/export")
@roles_required("Admin", "Inventory Manager", "Analyst")
def export_csv():
    db = get_db()
    rows = db.execute("SELECT name,sku,category,price,stock FROM products ORDER BY id").fetchall()
    db.close()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["name","sku","category","price","stock"])
    writer.writerows([tuple(r) for r in rows])
    mem = io.BytesIO(output.getvalue().encode("utf-8"))
    return send_file(mem, mimetype="text/csv", as_attachment=True, download_name="inventory-export.csv")

@app.post("/api/prompt")
@roles_required("Admin", "Inventory Manager", "Analyst")
def prompt():
    text = (request.get_json(silent=True) or {}).get("prompt","").strip()
    lower = text.lower()
    if not text: return jsonify({"error":"Enter a prompt"}), 400
    if lower in ("show products","list products","show inventory"):
        db=get_db(); rows=db.execute("SELECT * FROM products ORDER BY id DESC").fetchall(); db.close()
        return jsonify({"type":"table","message":f"Found {len(rows)} products","data":[dict(r) for r in rows]})
    if "low stock" in lower:
        db=get_db(); rows=db.execute("SELECT * FROM products WHERE stock < 5 ORDER BY stock").fetchall(); db.close()
        return jsonify({"type":"table","message":f"{len(rows)} products have fewer than 5 units","data":[dict(r) for r in rows]})
    if "dashboard" in lower or "summary" in lower or "total stock" in lower:
        db=get_db(); row=db.execute("""SELECT COUNT(*) products,COALESCE(SUM(stock),0) units,
          COALESCE(ROUND(SUM(price*stock),2),0) inventory_value,
          SUM(CASE WHEN stock<5 THEN 1 ELSE 0 END) low_stock FROM products""").fetchone(); db.close()
        return jsonify({"type":"summary","message":"Inventory summary generated","data":dict(row)})
    if lower.startswith("add product"):
        # Example: add product | name | sku | category | price | stock
        parts=[p.strip() for p in text.split("|")]
        if len(parts)!=6: return jsonify({"error":"Use: add product | name | sku | category | price | stock"}),400
        if session["role"] not in ("Admin","Inventory Manager"): return jsonify({"error":"Permission denied"}),403
        try:
            db=get_db(); cur=db.execute("INSERT INTO products(name,sku,category,price,stock) VALUES(?,?,?,?,?)",
              (parts[1],parts[2],parts[3],float(parts[4]),int(parts[5])))
            db.commit(); row=db.execute("SELECT * FROM products WHERE id=?",(cur.lastrowid,)).fetchone(); db.close()
            return jsonify({"type":"created","message":"Product added","data":dict(row)})
        except Exception as e: return jsonify({"error":str(e)}),400
    return jsonify({"message":"I can show products, find low stock, generate dashboard summary, or add a product using the documented format.",
                    "supported_prompts":["show products","low stock products","dashboard summary",
                    "add product | T-shirt | SKU-101 | Tops | 799 | 12"]})

@app.get("/agent/products")
@agent_required
def agent_products():
    db=get_db(); rows=db.execute("SELECT id,name,sku,category,price,stock FROM products").fetchall(); db.close()
    return jsonify({"products":[dict(r) for r in rows]})

@app.get("/agent/inventory/low-stock")
@agent_required
def agent_low_stock():
    db=get_db(); rows=db.execute("SELECT id,name,sku,stock FROM products WHERE stock<5").fetchall(); db.close()
    return jsonify({"low_stock_products":[dict(r) for r in rows]})

@app.get("/agent/dashboard")
@agent_required
def agent_dashboard():
    db=get_db(); row=db.execute("""SELECT COUNT(*) products,COALESCE(SUM(stock),0) units,
      COALESCE(SUM(price*stock),0) inventory_value FROM products""").fetchone(); db.close()
    return jsonify(dict(row))

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT",5000)), debug=False)
