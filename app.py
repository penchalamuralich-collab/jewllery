import os
import sqlite3
import secrets
import string
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, abort
)
from werkzeug.security import generate_password_hash, check_password_hash


# ---------------- APP CONFIGURATION ----------------

app = Flask(__name__)
app.secret_key = "sri_anandha_jewelers_secret_key"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")


# ---------------- DATABASE CONNECTION ----------------

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ---------------- DATABASE INITIALIZATION ----------------

def init_db():

    conn = get_db()

    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        phone TEXT,
        password TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL,
        description TEXT,
        image TEXT,
        details TEXT
    );

    CREATE TABLE IF NOT EXISTS wishlist (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        UNIQUE(user_id, product_id),
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(product_id) REFERENCES products(id)
    );

    CREATE TABLE IF NOT EXISTS cart (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER DEFAULT 1,
        UNIQUE(user_id, product_id),
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(product_id) REFERENCES products(id)
    );

    CREATE TABLE IF NOT EXISTS quiz_questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT NOT NULL,
        option1 TEXT NOT NULL,
        option2 TEXT NOT NULL,
        option3 TEXT NOT NULL,
        option4 TEXT NOT NULL,
        correct_answer INTEGER NOT NULL
    );

    CREATE TABLE IF NOT EXISTS quiz_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        score INTEGER NOT NULL,
        total_questions INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS coupons (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        code TEXT UNIQUE NOT NULL,
        discount INTEGER DEFAULT 10,
        used INTEGER DEFAULT 0,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_number TEXT UNIQUE NOT NULL,
        user_id INTEGER NOT NULL,
        customer_name TEXT NOT NULL,
        phone TEXT,
        address TEXT,
        city TEXT,
        state TEXT,
        pincode TEXT,
        subtotal REAL DEFAULT 0,
        discount REAL DEFAULT 0,
        total REAL DEFAULT 0,
        payment_method TEXT DEFAULT 'Cash on Delivery',
        status TEXT DEFAULT 'Confirmed',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        product_id INTEGER,
        product_name TEXT NOT NULL,
        price REAL NOT NULL,
        quantity INTEGER NOT NULL,
        FOREIGN KEY(order_id) REFERENCES orders(id)
    );

    CREATE TABLE IF NOT EXISTS contact_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        phone TEXT,
        subject TEXT,
        message TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Seed products only when the products table is empty
    product_count = conn.execute(
        "SELECT COUNT(*) FROM products"
    ).fetchone()[0]

    if product_count == 0:

        products = [
            (
                "Bridal Gold Necklace",
                "Bridal Necklaces",
                45000,
                "Traditional South Indian bridal necklace.",
                "https://images.unsplash.com/photo-1599643478518-a784e5dc4c8f",
                "Beautiful bridal necklace design."
            ),
            (
                "Traditional Haram",
                "Haram Sets",
                65000,
                "Elegant traditional long haram set.",
                "https://images.unsplash.com/photo-1611652022419-a9419f74343d",
                "Perfect for wedding occasions."
            ),
            (
                "Temple Jewellery Set",
                "Temple Jewellery",
                35000,
                "Traditional temple jewellery design.",
                "https://images.unsplash.com/photo-1617038220319-276d3cfab638",
                "Classic temple jewellery collection."
            ),
            (
                "Antique Necklace",
                "Antique Jewellery",
                28000,
                "Beautiful antique finish jewellery.",
                "https://images.unsplash.com/photo-1611652022419-a9419f74343d",
                "Traditional antique jewellery."
            ),
            (
                "Gold Bangles",
                "Gold Bangles",
                22000,
                "Traditional gold bangles.",
                "https://images.unsplash.com/photo-1611591437281-460bfbe1220a",
                "Elegant bangles for special occasions."
            ),
            (
                "Designer Earrings",
                "Earrings",
                12000,
                "Beautiful traditional earrings.",
                "https://images.unsplash.com/photo-1630019852942-f89202989a59",
                "Elegant earrings collection."
            ),
            (
                "Bridal Vaddanam",
                "Vaddanam",
                55000,
                "Traditional bridal waist belt.",
                "https://images.unsplash.com/photo-1617038220319-276d3cfab638",
                "Beautiful South Indian bridal vaddanam."
            ),
            (
                "Maang Tikka",
                "Maang Tikka",
                8500,
                "Traditional maang tikka design.",
                "https://images.unsplash.com/photo-1611652022419-a9419f74343d",
                "Perfect bridal hair jewellery."
            ),
            (
                "Bridal Jewellery Set",
                "Bridal Jewellery Sets",
                75000,
                "Complete South Indian bridal jewellery set.",
                "https://images.unsplash.com/photo-1599643478518-a784e5dc4c8f",
                "Complete wedding jewellery collection."
            )
        ]

        conn.executemany("""
            INSERT INTO products
            (name, category, price, description, image, details)
            VALUES (?, ?, ?, ?, ?, ?)
        """, products)

    # Seed quiz questions only when empty
    question_count = conn.execute(
        "SELECT COUNT(*) FROM quiz_questions"
    ).fetchone()[0]

    if question_count == 0:

        questions = [
            ("Which metal is commonly used in traditional gold jewellery?",
             "Gold", "Iron", "Plastic", "Wood", 1),

            ("Which jewellery is worn around the waist?",
             "Earrings", "Vaddanam", "Ring", "Chain", 2),

            ("Which jewellery is traditionally worn on the forehead?",
             "Bangles", "Haram", "Maang Tikka", "Anklet", 3),

            ("Which jewellery is worn on the wrists?",
             "Bangles", "Necklace", "Earrings", "Vaddanam", 1),

            ("Which jewellery is worn around the neck?",
             "Anklet", "Necklace", "Ring", "Bangle", 2),

            ("Temple jewellery is inspired by what?",
             "Sports", "Nature only", "Temple art and designs", "Technology", 3),

            ("Which jewellery is commonly part of bridal collections?",
             "Bridal Haram", "Sports Watch", "Belt", "Cap", 1),

            ("Which jewellery is worn on the ears?",
             "Vaddanam", "Earrings", "Maang Tikka", "Necklace", 2),

            ("What is a jewellery set?",
             "One shoe", "A watch", "Matching jewellery pieces", "A bag", 3),

            ("Which jewellery is commonly worn by South Indian brides?",
             "Temple Jewellery", "Sports Shoes", "Cap", "Gloves", 1)
        ]

        conn.executemany("""
            INSERT INTO quiz_questions
            (question, option1, option2, option3, option4, correct_answer)
            VALUES (?, ?, ?, ?, ?, ?)
        """, questions)

    conn.commit()
    conn.close()


# ---------------- LOGIN REQUIRED ----------------

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


# ---------------- HOME ----------------

@app.route("/")
def home():

    conn = get_db()

    products = conn.execute(
        "SELECT * FROM products ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template("index.html", products=products)


# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if not name or not email or not password:
            flash("Please fill all required fields.", "danger")
            return redirect(url_for("register"))

        if password != confirm:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("register"))

        if len(password) < 6:
            flash("Password must contain at least 6 characters.", "danger")
            return redirect(url_for("register"))

        conn = get_db()

        try:
            conn.execute("""
                INSERT INTO users (full_name, email, phone, password)
                VALUES (?, ?, ?, ?)
            """, (
                name,
                email,
                phone,
                generate_password_hash(password)
            ))

            conn.commit()
            flash("Registration successful. Please login.", "success")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            flash("Email already registered.", "danger")

        finally:
            conn.close()

    return render_template("register.html")


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user["password"], password):

            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["full_name"]

            flash("Welcome to JayaSudha Jewelers!", "success")
            return redirect(url_for("home"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


# ---------------- LOGOUT ----------------

@app.route("/logout")
@login_required
def logout():

    session.clear()
    flash("You have been logged out.", "success")

    return redirect(url_for("home"))


# ---------------- COLLECTIONS ----------------

@app.route("/collections")
def collections():

    conn = get_db()

    categories = conn.execute("""
        SELECT DISTINCT category FROM products
        ORDER BY category
    """).fetchall()

    products = conn.execute(
        "SELECT * FROM products"
    ).fetchall()

    conn.close()

    return render_template(
        "collections.html",
        categories=categories,
        products=products
    )


# ---------------- CATEGORY ----------------

@app.route("/category/<path:category_name>")
def category(category_name):

    conn = get_db()

    products = conn.execute("""
        SELECT * FROM products
        WHERE category = ?
    """, (category_name,)).fetchall()

    conn.close()

    return render_template(
        "category.html",
        products=products,
        category_name=category_name
    )


# ---------------- PRODUCT DETAILS ----------------

@app.route("/product/<int:product_id>")
def product_details(product_id):

    conn = get_db()

    product = conn.execute(
        "SELECT * FROM products WHERE id = ?",
        (product_id,)
    ).fetchone()

    conn.close()

    if product is None:
        abort(404)

    return render_template(
        "product_details.html",
        product=product
    )


# ---------------- WISHLIST ----------------

@app.route("/wishlist")
@login_required
def wishlist():

    conn = get_db()

    products = conn.execute("""
        SELECT products.*
        FROM wishlist
        JOIN products ON wishlist.product_id = products.id
        WHERE wishlist.user_id = ?
    """, (session["user_id"],)).fetchall()

    conn.close()

    return render_template(
        "wishlist.html",
        products=products,
        wishlist=products
    )


@app.route("/wishlist/add/<int:product_id>", methods=["POST"])
@login_required
def add_wishlist(product_id):

    conn = get_db()

    product = conn.execute(
        "SELECT id FROM products WHERE id = ?",
        (product_id,)
    ).fetchone()

    if product is None:
        conn.close()
        abort(404)

    conn.execute("""
        INSERT OR IGNORE INTO wishlist (user_id, product_id)
        VALUES (?, ?)
    """, (session["user_id"], product_id))

    conn.commit()
    conn.close()

    flash("Product added to wishlist.", "success")

    return redirect(url_for("wishlist"))


@app.route("/wishlist/remove/<int:product_id>", methods=["POST"])
@login_required
def remove_wishlist(product_id):

    conn = get_db()

    conn.execute("""
        DELETE FROM wishlist
        WHERE user_id = ? AND product_id = ?
    """, (session["user_id"], product_id))

    conn.commit()
    conn.close()

    flash("Product removed from wishlist.", "success")

    return redirect(url_for("wishlist"))


@app.route("/wishlist/move/<int:product_id>", methods=["POST"])
@login_required
def move_to_cart(product_id):

    conn = get_db()

    conn.execute("""
        INSERT INTO cart (user_id, product_id, quantity)
        VALUES (?, ?, 1)
        ON CONFLICT(user_id, product_id)
        DO UPDATE SET quantity = quantity + 1
    """, (session["user_id"], product_id))

    conn.execute("""
        DELETE FROM wishlist
        WHERE user_id = ? AND product_id = ?
    """, (session["user_id"], product_id))

    conn.commit()
    conn.close()

    flash("Product moved to cart.", "success")

    return redirect(url_for("wishlist"))


# ---------------- ADD TO CART ----------------

@app.route("/cart/add/<int:product_id>", methods=["POST"])
@login_required
def add_cart(product_id):

    conn = get_db()

    product = conn.execute(
        "SELECT id FROM products WHERE id = ?",
        (product_id,)
    ).fetchone()

    if product is None:
        conn.close()
        abort(404)

    conn.execute("""
        INSERT INTO cart (user_id, product_id, quantity)
        VALUES (?, ?, 1)
        ON CONFLICT(user_id, product_id)
        DO UPDATE SET quantity = quantity + 1
    """, (session["user_id"], product_id))

    conn.commit()
    conn.close()

    flash("Product added to cart.", "success")

    return redirect(url_for("cart"))


# ---------------- CART ----------------

@app.route("/cart")
@login_required
def cart():

    conn = get_db()

    items = conn.execute("""
        SELECT products.*, cart.quantity,
        products.price * cart.quantity AS item_total
        FROM cart
        JOIN products ON cart.product_id = products.id
        WHERE cart.user_id = ?
    """, (session["user_id"],)).fetchall()

    subtotal = sum(item["item_total"] for item in items)

    discount = 0
    coupon_code = session.get("coupon_code")

    if coupon_code:

        coupon = conn.execute("""
            SELECT * FROM coupons
            WHERE user_id = ? AND code = ? AND used = 0
        """, (session["user_id"], coupon_code)).fetchone()

        if coupon:
            discount = subtotal * coupon["discount"] / 100
        else:
            session.pop("coupon_code", None)

    conn.close()

    total = subtotal - discount

    return render_template(
        "cart.html",
        items=items,
        cart=items,
        subtotal=subtotal,
        discount=discount,
        total=total
    )


# ---------------- UPDATE CART ----------------

@app.route("/cart/update/<int:product_id>", methods=["POST"])
@login_required
def update_cart(product_id):

    try:
        quantity = int(request.form.get("quantity", 1))
    except ValueError:
        quantity = 1

    conn = get_db()

    if quantity <= 0:
        conn.execute("""
            DELETE FROM cart
            WHERE user_id = ? AND product_id = ?
        """, (session["user_id"], product_id))
    else:
        conn.execute("""
            UPDATE cart SET quantity = ?
            WHERE user_id = ? AND product_id = ?
        """, (quantity, session["user_id"], product_id))

    conn.commit()
    conn.close()

    return redirect(url_for("cart"))


# ---------------- REMOVE CART ITEM ----------------

@app.route("/cart/remove/<int:product_id>", methods=["POST"])
@login_required
def remove_cart(product_id):

    conn = get_db()

    conn.execute("""
        DELETE FROM cart
        WHERE user_id = ? AND product_id = ?
    """, (session["user_id"], product_id))

    conn.commit()
    conn.close()

    flash("Product removed from cart.", "success")

    return redirect(url_for("cart"))


# ---------------- APPLY COUPON ----------------

@app.route("/coupon/apply", methods=["POST"])
@login_required
def apply_coupon():

    code = request.form.get("coupon_code", "").strip().upper()

    conn = get_db()

    coupon = conn.execute("""
        SELECT * FROM coupons
        WHERE user_id = ? AND code = ? AND used = 0
    """, (session["user_id"], code)).fetchone()

    conn.close()

    if coupon:
        session["coupon_code"] = code
        flash("Coupon applied successfully.", "success")
    else:
        flash("Invalid or already used coupon.", "danger")

    return redirect(url_for("cart"))


@app.route("/coupon/remove", methods=["POST"])
@login_required
def remove_coupon():

    session.pop("coupon_code", None)

    flash("Coupon removed.", "success")

    return redirect(url_for("cart"))


# ---------------- JEWELLERY QUIZ ----------------

@app.route("/quiz", methods=["GET", "POST"])
@login_required
def quiz():

    conn = get_db()

    questions = conn.execute(
        "SELECT * FROM quiz_questions ORDER BY id"
    ).fetchall()

    if request.method == "POST":

        score = 0

        for question in questions:

            answer = request.form.get(str(question["id"]))

            if answer and answer.isdigit():
                if int(answer) == question["correct_answer"]:
                    score += 1

        total = len(questions)

        conn.execute("""
            INSERT INTO quiz_results
            (user_id, score, total_questions)
            VALUES (?, ?, ?)
        """, (session["user_id"], score, total))
        coupon_code = None
        passed = score >= 7

        if passed:
            coupon_code = (
                "SAJ10-" +
                "".join(
                    secrets.choice(string.ascii_uppercase + string.digits)
                    for _ in range(6)
                )
            )

            conn.execute("""
                INSERT INTO coupons (user_id, code, discount)
                VALUES (?, ?, 10)
            """, (session["user_id"], coupon_code))

        conn.commit()
        conn.close()

        return render_template(
            "quiz_result.html",
            score=score,
            total=total,
            passed=passed,
            coupon=coupon_code,
            coupon_code=coupon_code
        )

    conn.close()

    return render_template("quiz.html", questions=questions)


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
@login_required
def dashboard():

    conn = get_db()

    user = conn.execute(
        "SELECT * FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()

    wishlist_count = conn.execute(
        "SELECT COUNT(*) FROM wishlist WHERE user_id = ?",
        (session["user_id"],)
    ).fetchone()[0]

    cart_count = conn.execute(
        "SELECT COALESCE(SUM(quantity), 0) FROM cart WHERE user_id = ?",
        (session["user_id"],)
    ).fetchone()[0]

    coupons = conn.execute("""
        SELECT * FROM coupons
        WHERE user_id = ?
        ORDER BY id DESC
    """, (session["user_id"],)).fetchall()

    quiz_results = conn.execute("""
        SELECT * FROM quiz_results
        WHERE user_id = ?
        ORDER BY id DESC
    """, (session["user_id"],)).fetchall()

    orders = conn.execute("""
        SELECT * FROM orders
        WHERE user_id = ?
        ORDER BY id DESC
    """, (session["user_id"],)).fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        user=user,
        wishlist_count=wishlist_count,
        cart_count=cart_count,
        coupons=coupons,
        quiz_results=quiz_results,
        orders=orders
    )


# ---------------- CHECKOUT ----------------

@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():

    conn = get_db()

    items = conn.execute("""
        SELECT products.*, cart.quantity,
        products.price * cart.quantity AS item_total
        FROM cart
        JOIN products ON cart.product_id = products.id
        WHERE cart.user_id = ?
    """, (session["user_id"],)).fetchall()

    if not items:
        conn.close()
        flash("Your cart is empty.", "warning")
        return redirect(url_for("cart"))

    subtotal = sum(item["item_total"] for item in items)

    discount = 0
    coupon = None
    coupon_code = session.get("coupon_code")

    if coupon_code:
        coupon = conn.execute("""
            SELECT * FROM coupons
            WHERE user_id = ? AND code = ? AND used = 0
        """, (session["user_id"], coupon_code)).fetchone()

        if coupon:
            discount = subtotal * coupon["discount"] / 100

    total = subtotal - discount

    if request.method == "POST":

        customer_name = request.form.get(
            "customer_name",
            request.form.get("name", "")
        ).strip()

        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        city = request.form.get("city", "").strip()
        state = request.form.get("state", "").strip()
        pincode = request.form.get("pincode", "").strip()

        payment_method = request.form.get(
            "payment_method", "Cash on Delivery"
        ).strip()

        if not all([
            customer_name, phone, address,
            city, pincode
        ]):
            conn.close()
            flash("Please fill all required address details.", "danger")
            return redirect(url_for("checkout"))

        order_number = "SAJ-" + secrets.token_hex(4).upper()

        cursor = conn.execute("""
            INSERT INTO orders (
                order_number, user_id, customer_name, phone,
                address, city, state, pincode,
                subtotal, discount, total, payment_method
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            order_number, session["user_id"], customer_name,
            phone, address, city, state, pincode,
            subtotal, discount, total, payment_method
        ))

        order_id = cursor.lastrowid

        for item in items:
            conn.execute("""
                INSERT INTO order_items (
                    order_id, product_id, product_name,
                    price, quantity
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                order_id, item["id"], item["name"],
                item["price"], item["quantity"]
            ))

        if coupon:
            conn.execute("""
                UPDATE coupons SET used = 1
                WHERE id = ?
            """, (coupon["id"],))

        conn.execute(
            "DELETE FROM cart WHERE user_id = ?",
            (session["user_id"],)
        )

        conn.commit()
        conn.close()

        session.pop("coupon_code", None)
        session["last_order_id"] = order_id

        return redirect(url_for(
            "order_success", order_id=order_id
        ))

    conn.close()

    return render_template(
        "checkout.html",
        items=items,
        cart=items,
        subtotal=subtotal,
        discount=discount,
        total=total
    )


# ---------------- ORDER SUCCESS ----------------

@app.route("/order-success/<int:order_id>")
@login_required
def order_success(order_id):

    if session.get("last_order_id") != order_id:
        abort(404)

    conn = get_db()

    order = conn.execute("""
        SELECT * FROM orders
        WHERE id = ? AND user_id = ?
    """, (order_id, session["user_id"])).fetchone()

    conn.close()

    if order is None:
        abort(404)

    return render_template(
        "order_success.html",
        order=order,
        order_id=order["order_number"]
    )


# ---------------- ABOUT ----------------

@app.route("/about")
def about():
    return render_template("about.html")


# ---------------- CONTACT ----------------

@app.route("/contact", methods=["GET", "POST"])
def contact():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not message:
            flash("Please fill all required fields.", "danger")
            return redirect(url_for("contact"))

        conn = get_db()

        conn.execute("""
            INSERT INTO contact_messages
            (name, email, phone, subject, message)
            VALUES (?, ?, ?, ?, ?)
        """, (name, email, phone, subject, message))

        conn.commit()
        conn.close()

        flash(
            "Your message has been submitted successfully.",
            "success"
        )

        return redirect(url_for("contact"))

    return render_template("contact.html")


# ---------------- 404 ERROR ----------------

@app.errorhandler(404)
def page_not_found(error):
    return "404 - Page Not Found", 404


# ---------------- START FLASK APPLICATION ----------------

if __name__ == "__main__":

    init_db()

    print("====================================")
    print(" SRI ANANDHA JEWELERS")
    print(" Flask application is starting...")
    print("====================================")

    app.run(host="0.0.0.0", debug=True)