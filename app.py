from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
import random
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"

# -----------------------
# DATABASE SETUP
# -----------------------
def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            score INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

init_db()

# -----------------------
# WORD LIST
# -----------------------
words = ["python", "flask", "developer", "puzzle", "programming"]

def scramble(word):
    word = list(word)
    random.shuffle(word)
    return "".join(word)

# -----------------------
# ROUTES
# -----------------------

@app.route("/")
def home():
    if "user" in session:
        return redirect("/dashboard")
    return redirect("/login")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", 
                      (username, password))
            conn.commit()
        except:
            return "Username already exists"
        conn.close()
        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", 
                  (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session["user"] = username
            return redirect("/dashboard")
        else:
            return "Invalid credentials"

    return render_template("login.html")


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/login")

    word = random.choice(words)
    scrambled = scramble(word)

    message = ""
    if request.method == "POST":
        guess = request.form["guess"]
        correct_word = request.form["correct_word"]

        if guess == correct_word:
            message = "Correct! +1 point 🎉"
            conn = sqlite3.connect("users.db")
            c = conn.cursor()
            c.execute("UPDATE users SET score = score + 1 WHERE username=?", 
                      (session["user"],))
            conn.commit()
            conn.close()
        else:
            message = f"Wrong! The word was '{correct_word}'"

    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("SELECT score FROM users WHERE username=?", 
              (session["user"],))
    score = c.fetchone()[0]
    conn.close()

    return render_template("dashboard.html", 
                           scrambled=scrambled, 
                           word=word, 
                           message=message,
                           score=score)


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")


@app.route("/leaderboard")
def leaderboard():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    c.execute("SELECT username, score FROM users ORDER BY score DESC")
    data = c.fetchall()

    conn.close()

    return render_template("leaderboard.html", leaderboard=data)


if __name__ == "__main__":
    app.run(debug=True)

