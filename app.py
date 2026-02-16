from flask import Flask, render_template, request, redirect, session, url_for, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"
UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

DATABASE = "users.db"

# ---------------- DATABASE INIT ----------------
# ---------------- DATABASE INIT ----------------
def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    # Users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    # Reviews table
    c.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            message TEXT NOT NULL,
            year TEXT NOT NULL
        )
    ''')

   

    # Wishlist table
    c.execute('''
        CREATE TABLE IF NOT EXISTS wishlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT,
            product_id INTEGER
        )
    ''')

    # Cart table
    c.execute('''
        CREATE TABLE IF NOT EXISTS cart (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT,
            product_id INTEGER
        )
    ''')

    conn.commit()
    conn.close()


# ---------------- INSERT SAMPLE PRODUCTS ----------------
def insert_sample_products():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM products")
    count = c.fetchone()[0]

    if count == 0:
        sample_products = [
            ("Engineering Calculator", 1200, "Scientific calculator for exams", "buy"),
            ("Hostel Mattress", 800, "Comfortable single bed mattress", "rent"),
            ("Mountain Cycle", 2500, "Good condition geared cycle", "buy"),
            ("Study Table", 500, "Wooden study table for hostel", "rent")
        ]

        c.executemany(
            "INSERT INTO products (name, price, description, category) VALUES (?, ?, ?, ?)",
            sample_products
        )

        conn.commit()

    conn.close()

insert_sample_products()

# ---------------- HOME ----------------
@app.route("/")
def home():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("SELECT name, message, year FROM reviews ORDER BY id DESC")
    reviews = c.fetchall()

    conn.close()

    return render_template(
        "index.html",
        user=session.get("user"),
        reviews=reviews
    )

# ---------------- EXPLORE PRODUCTS ----------------
@app.route("/explore")
def explore():

    category = request.args.get("category", "all")

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    if category == "buy":
        c.execute("SELECT * FROM products WHERE category='buy'")
    elif category == "rent":
        c.execute("SELECT * FROM products WHERE category='rent'")
    else:
        c.execute("SELECT * FROM products")

    products = c.fetchall()
    conn.close()

    return render_template("explore.html", products=products, category=category)

# ---------------- PRODUCT DETAIL ----------------
@app.route("/product/<int:product_id>")
def product_detail(product_id):

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("SELECT * FROM products WHERE id=?", (product_id,))
    product = c.fetchone()

    conn.close()

    if not product:
        flash("Product not found.")
        return redirect(url_for("explore"))

    return render_template("product_detail.html", product=product)

# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():

    if session.get("user"):
        return redirect(url_for("home"))

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()

        try:
            c.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, password)
            )
            conn.commit()
            conn.close()

            flash("Account created successfully! Please login.")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            conn.close()
            flash("User already exists!")
            return redirect(url_for("signup"))

    return render_template("signup.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if session.get("user"):
        return redirect(url_for("home"))

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email=?", (email,))
        user = c.fetchone()
        conn.close()

        if user and check_password_hash(user[3], password):
            session["user"] = user[1]
            flash("Logged in successfully!")
            return redirect(url_for("home"))
        else:
            flash("Invalid credentials!")
            return redirect(url_for("login"))

    return render_template("login.html")

# ---------------- ADD REVIEW ----------------
@app.route("/add_review", methods=["GET", "POST"])
def add_review():

    if not session.get("user"):
        flash("Please login to add a review.")
        return redirect(url_for("login"))

    if request.method == "POST":
        name = session.get("user")
        message = request.form["message"]
        year = request.form["year"]

        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()

        c.execute(
            "INSERT INTO reviews (name, message, year) VALUES (?, ?, ?)",
            (name, message, year)
        )

        conn.commit()
        conn.close()

        flash("Review added successfully!")
        return redirect(url_for("home"))

    return render_template("review.html")
@app.route("/fix_db")
def fix_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    try:
        c.execute("ALTER TABLE products ADD COLUMN short_desc TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE products ADD COLUMN detailed_desc TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE products ADD COLUMN category TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE products ADD COLUMN image1 TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE products ADD COLUMN image2 TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE products ADD COLUMN image3 TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE products ADD COLUMN image4 TEXT")
    except:
        pass

    try:
        c.execute("ALTER TABLE products ADD COLUMN image5 TEXT")
    except:
        pass

    conn.commit()
    conn.close()

    return "Database Fixed Successfully!"
@app.route("/check_db")
def check_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("PRAGMA table_info(products)")
    columns = c.fetchall()

    conn.close()
    return str(columns)
@app.route("/rebuild_products")
def rebuild_products():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    # Create new table
   

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Logged out successfully!")
    return redirect(url_for("home"))


# ---------------- ADD TO WISHLIST ----------------
@app.route("/add_to_wishlist/<int:product_id>")
def add_to_wishlist(product_id):

    if not session.get("user"):
        return redirect(url_for("login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("INSERT INTO wishlist (user, product_id) VALUES (?, ?)",
              (session["user"], product_id))

    conn.commit()
    conn.close()

    return redirect(url_for("product_detail", product_id=product_id))


# ---------------- ADD TO CART ----------------
@app.route("/add_to_cart/<int:product_id>")
def add_to_cart(product_id):

    if not session.get("user"):
        return redirect(url_for("login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("INSERT INTO cart (user, product_id) VALUES (?, ?)",
              (session["user"], product_id))

    conn.commit()
    conn.close()

    return redirect(url_for("product_detail", product_id=product_id))

# ---------------- SELL PRODUCT ----------------
@app.route("/sell", methods=["GET", "POST"])
def sell():

    if not session.get("user"):
        return redirect(url_for("login"))

    if request.method == "POST":

        name = request.form["name"]
        price = request.form["price"]
        short_desc = request.form["short_desc"]
        detailed_desc = request.form["detailed_desc"]
        category = request.form["category"]  # buy or rent

        images = []

        for i in range(1, 6):
            file = request.files.get(f"image{i}")
            if file and file.filename != "":
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
                images.append(filename)
            else:
                images.append(None)

        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()

        c.execute('''
            INSERT INTO products
            (name, price, short_desc, detailed_desc, category,
             image1, image2, image3, image4, image5)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (name, price, short_desc, detailed_desc, category,
              images[0], images[1], images[2], images[3], images[4]))

        conn.commit()
        conn.close()

        return redirect(url_for("explore", category=category))

    return render_template("sell.html")

# ---------------- CHAT SELLER ----------------
@app.route("/chat_seller/<int:product_id>")
def chat_seller(product_id):
    return "Chat feature coming soon!"


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)

