import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

from datetime import datetime
from pathlib import Path
import re
import unicodedata

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev_key")

DB_PATH = Path("database/db.sqlite3")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# --- Utils for dynamic contact tables by subject ---
def _slugify(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^A-Za-z0-9]+", "_", value).strip("_").lower()
    return value or "general"

def _contact_table_for_subject(subj: str) -> str:
    slug = _slugify(subj)
    return f"contacts_{slug}"


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/services')
def services():
    return render_template('services.html')

@app.route('/portfolio')
def portfolio():
    return render_template('portfolio.html')

@app.route('/tarifs')
def tarifs():
    return render_template('tarifs.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()

        if not name or not email or not subject or not message:
            flash("Veuillez remplir tous les champs.", "error")
        else:
            conn = get_db_connection()
            cur = conn.cursor()

            # Master table
            cur.execute('''
                CREATE TABLE IF NOT EXISTS contacts_master (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    email TEXT,
                    subject TEXT,
                    message TEXT,
                    created_at TEXT
                )
            ''')
            cur.execute(
                'INSERT INTO contacts_master (name, email, subject, message, created_at) VALUES (?, ?, ?, ?, ?)',
                (name, email, subject, message, datetime.now().isoformat(timespec='seconds'))
            )

            # Subject-specific table
            table_name = _contact_table_for_subject(subject)
            cur.execute(f'''
                CREATE TABLE IF NOT EXISTS {table_name} (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    email TEXT,
                    message TEXT,
                    created_at TEXT
                )
            ''')
            cur.execute(
                f'INSERT INTO {table_name} (name, email, message, created_at) VALUES (?, ?, ?, ?)',
                (name, email, message, datetime.now().isoformat(timespec='seconds'))
            )

            conn.commit()
            conn.close()
            flash('Votre message a été envoyé avec succès !', "success")
            return redirect(url_for('contact'))

    return render_template('contact.html')

@app.route("/db")
def db_browser():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # Récupérer les noms de tables
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name;")
    tables = [r["name"] for r in cur.fetchall()]

    out = {}
    for tname in tables:
        # Colonnes
        cur.execute(f"PRAGMA table_info({tname});")
        cols = [r["name"] for r in cur.fetchall()]

        cur.execute(f"SELECT * FROM {tname};")  
        #Limiter le nombre de lignes :
        #cur.execute(f"SELECT * FROM {tname} LIMIT 100;")
        rows = [list(row) for row in cur.fetchall()]

        out[tname] = {"columns": cols, "rows": rows}

    conn.close()
    return render_template(
        "db_browser.html",
        db_name=DB_PATH.name,
        tables=out,
        current_year=datetime.now().year,
        active_page=None
    )
  
if __name__ == '__main__':
    app.run(debug=True)
