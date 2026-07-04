from __future__ import annotations

import os
import sqlite3
from datetime import datetime

from flask import Flask, flash, g, redirect, render_template, request, Response, url_for
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["SECRET_KEY"] = "kwera-fashion-secret-key"
app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "static", "uploads")
app.config["SITE_URL"] = os.environ.get("SITE_URL", "https://example.com")
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect("kwera_fashions.db")
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(exception: Exception | None = None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


app.teardown_appcontext(close_db)


def init_db() -> None:
    db = get_db()
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            description TEXT NOT NULL,
            image_filename TEXT
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            quantity INTEGER NOT NULL,
            total REAL NOT NULL,
            delivery_address TEXT NOT NULL,
            notes TEXT,
            created_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending'
        );
        """
    )
    db.commit()

    product_count = db.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if product_count == 0:
        sample_products = [
            (
                "Elegant Dress",
                "Women",
                42.50,
                "A stylish evening dress perfect for parties and special occasions.",
                None,
            ),
            (
                "Classic Shirt",
                "Men",
                24.00,
                "A clean and comfortable everyday shirt for casual wear.",
                None,
            ),
            (
                "Summer Tote",
                "Accessories",
                18.75,
                "A trendy tote bag ideal for daily use and travel.",
                None,
            ),
        ]
        db.executemany(
            "INSERT INTO products(name, category, price, description, image_filename) VALUES (?, ?, ?, ?, ?)",
            sample_products,
        )
        db.commit()


with app.app_context():
    init_db()


@app.route("/")
def index():
    db = get_db()
    products = db.execute(
        "SELECT * FROM products ORDER BY id DESC LIMIT 6"
    ).fetchall()
    return render_template("index.html", products=products)


@app.route("/products")
def products():
    db = get_db()
    all_products = db.execute(
        "SELECT * FROM products ORDER BY id DESC"
    ).fetchall()
    return render_template("products.html", products=all_products)


@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        price = request.form.get("price", "")
        description = request.form.get("description", "").strip()

        if not all([name, category, price, description]):
            flash("Please fill out all product details.")
            return redirect(url_for("upload"))

        try:
            price_value = float(price)
        except ValueError:
            flash("Price must be a valid number.")
            return redirect(url_for("upload"))

        image_filename = None
        file = request.files.get("image")
        if file and file.filename != "":
            if allowed_file(file.filename):
                filename = secure_filename(file.filename)
                image_filename = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{filename}"
                file.save(os.path.join(app.config["UPLOAD_FOLDER"], image_filename))
            else:
                flash("Only PNG, JPG, and WEBP images are allowed.")
                return redirect(url_for("upload"))

        db = get_db()
        db.execute(
            "INSERT INTO products(name, category, price, description, image_filename) VALUES (?, ?, ?, ?, ?)",
            (name, category, price_value, description, image_filename),
        )
        db.commit()
        flash("Product uploaded successfully.")
        return redirect(url_for("products"))

    return render_template("upload.html")


@app.route("/book", methods=["POST"])
def book():
    product_id = request.form.get("product_id")
    quantity = request.form.get("quantity", 1)
    customer_name = request.form.get("customer_name", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip()
    address = request.form.get("address", "").strip()
    notes = request.form.get("notes", "").strip()

    if not all([product_id, customer_name, phone, address]):
        flash("Please complete all required order details.")
        return redirect(url_for("products"))

    try:
        quantity_value = int(quantity)
        if quantity_value <= 0:
            raise ValueError
    except ValueError:
        flash("Quantity must be a positive number.")
        return redirect(url_for("products"))

    db = get_db()
    product = db.execute(
        "SELECT id, name, price FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    if product is None:
        flash("Selected product was not found.")
        return redirect(url_for("products"))

    total = float(product["price"]) * quantity_value
    created_at = datetime.utcnow().replace(microsecond=0).isoformat() + "Z"

    db.execute(
        """
        INSERT INTO orders(
            product_id, product_name, customer_name, phone, email, quantity, total,
            delivery_address, notes, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            product["id"],
            product["name"],
            customer_name,
            phone,
            email,
            quantity_value,
            total,
            address,
            notes,
            created_at,
        ),
    )
    db.commit()
    flash("Your order has been booked successfully.")
    return redirect(url_for("index"))


@app.route("/orders")
def orders():
    db = get_db()
    order_rows = db.execute(
        "SELECT * FROM orders ORDER BY id DESC"
    ).fetchall()
    return render_template("orders.html", orders=order_rows)


@app.route("/sitemap.xml")
def sitemap():
    xml = f"""<?xml version=\"1.0\" encoding=\"UTF-8\"?>
<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\">
  <url>
    <loc>{app.config['SITE_URL']}/</loc>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>{app.config['SITE_URL']}/products</loc>
    <changefreq>weekly</changefreq>
    <priority>0.8</priority>
  </url>
  <url>
    <loc>{app.config['SITE_URL']}/upload</loc>
    <changefreq>monthly</changefreq>
    <priority>0.5</priority>
  </url>
</urlset>
"""
    return Response(xml, mimetype="application/xml")


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
http://localhost