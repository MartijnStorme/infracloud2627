import os
import sqlite3
from flask import Flask, g, redirect, render_template_string, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-verander-mij")
DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
        """
    )
    db.commit()
    db.close()


BASE_STYLE = """
<style>
  body { font-family: Arial, sans-serif; max-width: 480px; margin: 40px auto; padding: 0 16px; }
  input { width: 100%; padding: 8px; margin: 6px 0 14px; box-sizing: border-box; }
  button { padding: 8px 14px; cursor: pointer; }
  .error { color: #b00020; margin-bottom: 12px; }
  .box { border: 1px solid #ccc; padding: 18px; border-radius: 6px; }
  nav { margin-bottom: 16px; }
  nav a { margin-right: 12px; }
</style>
"""

SIGNUP_HTML = """
<!doctype html>
<html>
<head><meta charset="utf-8"><title>Registreren — flask_app_login</title>""" + BASE_STYLE + """</head>
<body>
  <nav><a href="/login">Inloggen</a> <a href="/signup">Registreren</a></nav>
  <div class="box">
    <h2>Registreren (Signup)</h2>
    {% if error %}<div class="error">{{ error }}</div>{% endif %}
    <form method="post">
      <label>Gebruikersnaam</label>
      <input type="text" name="username" required autofocus>
      <label>Wachtwoord</label>
      <input type="password" name="password" required>
      <button type="submit">Account aanmaken</button>
    </form>
  </div>
</body>
</html>
"""

LOGIN_HTML = """
<!doctype html>
<html>
<head><meta charset="utf-8"><title>Inloggen — flask_app_login</title>""" + BASE_STYLE + """</head>
<body>
  <nav><a href="/login">Inloggen</a> <a href="/signup">Registreren</a></nav>
  <div class="box">
    <h2>Inloggen (Login)</h2>
    {% if error %}<div class="error">{{ error }}</div>{% endif %}
    <form method="post">
      <label>Gebruikersnaam</label>
      <input type="text" name="username" required autofocus>
      <label>Wachtwoord</label>
      <input type="password" name="password" required>
      <button type="submit">Inloggen</button>
    </form>
  </div>
</body>
</html>
"""

DASHBOARD_HTML = """
<!doctype html>
<html>
<head><meta charset="utf-8"><title>Dashboard — flask_app_login</title>""" + BASE_STYLE + """</head>
<body>
  <div class="box">
    <h2>Welkom, {{ username }}!</h2>
    <p>Je bent succesvol geauthenticeerd in <strong>flask_app_login</strong> op de LABVM.</p>
    <form method="post" action="/logout">
      <button type="submit">Uitloggen</button>
    </form>
  </div>
</body>
</html>
"""


@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password:
            error = "Vul zowel een gebruikersnaam als een wachtwoord in."
        else:
            db = get_db()
            existing = db.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
            if existing:
                error = "Deze gebruikersnaam bestaat al."
            else:
                db.execute(
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    (username, generate_password_hash(password)),
                )
                db.commit()
                return redirect(url_for("login"))
    return render_template_string(SIGNUP_HTML, error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if user is None or not check_password_hash(user["password_hash"], password):
            error = "Ongeldige gebruikersnaam of wachtwoord."
        else:
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            next_url = request.args.get("next") or url_for("dashboard")
            return redirect(next_url)
    return render_template_string(LOGIN_HTML, error=error)


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login", next=request.path))
    return render_template_string(DASHBOARD_HTML, username=session.get("username"))


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5051)
