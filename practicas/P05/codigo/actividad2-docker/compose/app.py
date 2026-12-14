from flask import Flask
import os
import psycopg

app = Flask(__name__)

@app.route("/")
def inicio():
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        with conn.cursor() as cur:
            cur.execute("CREATE TABLE IF NOT EXISTS visitas (id SERIAL PRIMARY KEY)")
            cur.execute("INSERT INTO visitas DEFAULT VALUES")
            cur.execute("SELECT COUNT(*) FROM visitas")
            total = cur.fetchone()[0]
    return (f"<h1>Práctica 5 - Sistemas Distribuidos</h1>"
            f"<h2>Docker Compose</h2>"
            f"<p>Visitas registradas en PostgreSQL: {total}</p>")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
