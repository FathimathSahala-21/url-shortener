from flask import Flask, request, redirect, render_template, url_for
import string, random, sqlite3, os
from contextlib import closing

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), "urls.db")

def init_db():
    with closing(sqlite3.connect(DB_PATH)) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                code TEXT PRIMARY KEY,
                long_url TEXT NOT NULL,
                clicks INTEGER NOT NULL DEFAULT 0
            )
        """)
        con.commit()

def generate_short_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def save_url(code, long_url):
    with closing(sqlite3.connect(DB_PATH)) as con:
        con.execute("INSERT INTO urls (code, long_url) VALUES (?, ?)", (code, long_url))
        con.commit()

def get_url(code):
    with closing(sqlite3.connect(DB_PATH)) as con:
        row = con.execute("SELECT long_url FROM urls WHERE code = ?", (code,)).fetchone()
        return row[0] if row else None

def increment_click(code):
    with closing(sqlite3.connect(DB_PATH)) as con:
        con.execute("UPDATE urls SET clicks = clicks + 1 WHERE code = ?", (code,))
        con.commit()

def code_exists(code):
    with closing(sqlite3.connect(DB_PATH)) as con:
        row = con.execute("SELECT 1 FROM urls WHERE code = ?", (code,)).fetchone()
        return row is not None

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        long_url = request.form["long_url"].strip()
        # add http:// if missing
        if not long_url.startswith(("http://", "https://")):
            long_url = "http://" + long_url
        # generate unique code
        code = generate_short_code()
        while code_exists(code):
            code = generate_short_code()
        save_url(code, long_url)
        short_url = request.host_url.rstrip("/") + "/" + code
        return render_template("index.html", short_url=short_url)
    return render_template("index.html")

@app.route("/<code>")
def go(code):
    long_url = get_url(code)
    if not long_url:
        return "Not Found", 404
    increment_click(code)
    return redirect(long_url, code=302)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
