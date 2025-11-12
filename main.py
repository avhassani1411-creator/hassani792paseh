from flask import Flask, render_template, request, redirect, url_for, session, flash
import json
import os
import sqlite3

app = Flask(__name__)
app.secret_key = "supersecretkey"

# مسیر نسبی پروژه (کار می‌کند روی ویندوز و لینوکس)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")
USERS_FILE = os.path.join(BASE_DIR, "users.json.txt")

# -----------------------
# ایجاد یا بارگذاری کاربران
# -----------------------
if not os.path.exists(USERS_FILE):
    # اگر فایل کاربران موجود نبود، بساز و دو کاربر نمونه اضافه کن
    default_users = {"user1": "pass1", "user2": "pass2"}
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(default_users, f, indent=4)

def load_users():
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

# -----------------------
# ایجاد جدول کالاها
# -----------------------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            quantity INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# -----------------------
# صفحات Flask
# -----------------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()
        users = load_users()
        if username in users and users[username] == password:
            session["user"] = username
            return redirect(url_for("index"))
        else:
            flash("❌ نام کاربری یا رمز عبور اشتباه است!", "error")
    return render_template("login.html")

@app.route("/index", methods=["GET", "POST"])
def index():
    init_db()  # اطمینان از وجود دیتابیس
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    if request.method == "POST":
        name = request.form.get("name")
        quantity = request.form.get("quantity", type=int)
        if name and quantity is not None:
            cursor.execute("INSERT INTO items (name, quantity) VALUES (?, ?)", (name, quantity))
            conn.commit()
            flash("✅ اطلاعات با موفقیت ذخیره شد!", "success")

    cursor.execute("SELECT * FROM items")
    items = cursor.fetchall()
    conn.close()
    return render_template("index.html", items=items)

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

# -----------------------
# اجرای برنامه
# -----------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
