from pathlib import Path
import sqlite3

from flask import Flask, flash, redirect, render_template, request, session, url_for

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "lab.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-development-key"


def get_db():
    """Open a SQLite connection for the local training application."""
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """Create the tables and insert one demonstration account if needed."""
    with get_db() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL
            )
            """
        )
        existing_user = db.execute(
            "SELECT id FROM users WHERE username = ?", ("student",)
        ).fetchone()
        if existing_user is None:
            db.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                ("student", "lab123"),
            )


@app.route("/")
def index():
    return render_template("index.html", username=session.get("username"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # INTENTIONALLY VULNERABLE FOR THIS LOCAL SECURITY LAB:
        # user input is concatenated into SQL instead of being parameterized.
        query = (
            f"SELECT * FROM users "
            f"WHERE username = '{username}' AND password = '{password}'"
        )

        try:
            with get_db() as db:
                user = db.execute(query).fetchone()
        except sqlite3.Error:
            user = None

        if user:
            session["username"] = user["username"]
            flash("Вы успешно вошли.", "success")
            return redirect(url_for("index"))

        flash("Неверный логин или пароль.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/comments", methods=["GET", "POST"])
def comments():
    if request.method == "POST":
        content = request.form.get("content", "").strip()
        if content:
            with get_db() as db:
                db.execute(
                    "INSERT INTO comments (content) VALUES (?)",
                    (content,),
                )
            flash("Комментарий добавлен.", "success")
        return redirect(url_for("comments"))

    with get_db() as db:
        all_comments = db.execute(
            "SELECT id, content FROM comments ORDER BY id DESC"
        ).fetchall()

    return render_template("comments.html", comments=all_comments)


if __name__ == "__main__":
    init_db()
    # Local-only binding: do not expose this intentionally vulnerable lab to a network.
    app.run(host="127.0.0.1", port=5000, debug=False)
