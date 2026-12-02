
import re
import sqlite3
from flask import Flask, render_template, request, flash

app = Flask(__name__)
app.secret_key = "my_secret_key"


def get_db_connection():
    conn = sqlite3.connect("users.db")
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def validate_user(name, email, phone):
    if not name or not name.replace(" ", "").isalpha():
        return "Invalid name! Use alphabets only."

    if not re.match(r'^[\w.-]+@[\w.-]+\.\w+$', email):
        return "Invalid email address!"

    if not phone.isdigit() or len(phone) != 10:
        return "Phone number must contain exactly 10 digits."

    return None


def check_duplicates(conn, email, phone):
    existing_email = conn.execute(
        "SELECT * FROM users WHERE email = ?", (email,)
    ).fetchone()

    existing_phone = conn.execute(
        "SELECT * FROM users WHERE phone = ?", (phone,)
    ).fetchone()

    return existing_email, existing_phone


@app.route('/')
def home():
    return render_template('index.html')


# Register user
@app.route('/add', methods=['POST'])
def add_user():

    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip().lower()
    phone = request.form.get('phone', '').strip()

    error = validate_user(name, email, phone)

    if error:
        flash(error, "error")
        return render_template('index.html')

    conn = get_db_connection()

    try:
        existing_email, existing_phone = check_duplicates(
            conn, email, phone
        )

        if existing_email:
            flash("Duplicate email already exists!", "error")

        elif existing_phone:
            flash("Duplicate phone number already exists!", "error")

        else:
            existing_name = conn.execute(
                "SELECT * FROM users WHERE LOWER(name) = LOWER(?)",
                (name,)
            ).fetchone()

            if existing_name:
                return render_template(
                    'index.html',
                    pending_user={
                        'name': name,
                        'email': email,
                        'phone': phone
                    }
                )

            conn.execute(
                "INSERT INTO users (name, email, phone) VALUES (?, ?, ?)",
                (name, email, phone)
            )
            conn.commit()
            flash("User registered successfully!", "success")

    finally:
        conn.close()

    return render_template('index.html')


# Confirm a possible duplicate is actually a different person
@app.route('/confirm', methods=['POST'])
def confirm_user():

    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip().lower()
    phone = request.form.get('phone', '').strip()

    error = validate_user(name, email, phone)

    if error:
        flash(error, "error")
        return render_template('index.html')

    conn = get_db_connection()

    try:
        existing_email, existing_phone = check_duplicates(
            conn, email, phone
        )

        if existing_email:
            flash("Duplicate email already exists!", "error")

        elif existing_phone:
            flash("Duplicate phone number already exists!", "error")

        else:
            conn.execute(
                "INSERT INTO users (name, email, phone) VALUES (?, ?, ?)",
                (name, email, phone)
            )
            conn.commit()
            flash("New record confirmed and saved successfully!", "success")

    finally:
        conn.close()

    return render_template('index.html')


# Display registered users
@app.route('/users')
def view_users():

    conn = get_db_connection()

    users = conn.execute(
        "SELECT * FROM users"
    ).fetchall()

    conn.close()

    return render_template('users.html', users=users)


if __name__ == '__main__':
    create_table()
    app.run(debug=True)
