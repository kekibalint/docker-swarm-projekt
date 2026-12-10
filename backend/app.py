import os
import time
import socket
import psycopg2
from flask import Flask, jsonify, request

app = Flask(__name__)


def read_password():
    path = os.environ.get("DB_PASSWORD_FILE")
    if path and os.path.exists(path):
        with open(path, newline="") as f:
            return f.read().rstrip("\n")
    return os.environ.get("DB_PASSWORD", "")


def get_conn():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "db"),
        dbname=os.environ.get("DB_NAME", "tasks"),
        user=os.environ.get("DB_USER", "app"),
        password=read_password(),
        connect_timeout=3,
    )


def init_db():
    # A DB lassabban indulhat, ezért újrapróbálkozunk.
    for _ in range(30):
        try:
            with get_conn() as conn, conn.cursor() as cur:
                cur.execute("SELECT pg_advisory_xact_lock(42)")
                cur.execute(
                    """CREATE TABLE IF NOT EXISTS tasks (
                           id SERIAL PRIMARY KEY,
                           title TEXT NOT NULL,
                           done BOOLEAN NOT NULL DEFAULT FALSE,
                           created_at TIMESTAMP NOT NULL DEFAULT NOW()
                       )"""
                )
            return
        except psycopg2.Error as e:
            print("DB hiba:", repr(e), flush=True)
            time.sleep(2)
    raise RuntimeError("Az adatbázis nem érhető el")


@app.get("/health")
def health():
    try:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute("SELECT 1")
        return jsonify(status="ok"), 200
    except Exception:
        return jsonify(status="db-unavailable"), 503


@app.get("/api/tasks")
def list_tasks():
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT id, title, done FROM tasks ORDER BY id DESC")
        rows = [{"id": r[0], "title": r[1], "done": r[2]} for r in cur.fetchall()]
    # A konténer neve megmutatja, melyik replika válaszolt (terheléselosztás demó).
    return jsonify(tasks=rows, served_by=socket.gethostname())


@app.post("/api/tasks")
def create_task():
    title = (request.get_json(silent=True) or {}).get("title", "").strip()
    if not title:
        return jsonify(error="A cím kötelező"), 400
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("INSERT INTO tasks (title) VALUES (%s) RETURNING id", (title[:200],))
        new_id = cur.fetchone()[0]
    return jsonify(id=new_id, title=title), 201


@app.post("/api/tasks/<int:task_id>/toggle")
def toggle_task(task_id):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("UPDATE tasks SET done = NOT done WHERE id = %s", (task_id,))
    return jsonify(ok=True)


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    return "", 204


init_db()
