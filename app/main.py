from flask import Flask, jsonify, request

app = Flask(__name__)

tasks = []
next_id = 1


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/tasks", methods=["GET"])
def list_tasks():
    return jsonify(tasks)


@app.route("/tasks", methods=["POST"])
def create_task():
    global next_id
    data = request.get_json(silent=True)
    if not data or not data.get("title"):
        return jsonify(error="title is required"), 400
    task = {"id": next_id, "title": data["title"], "done": False}
    tasks.append(task)
    next_id += 1
    return jsonify(task), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
import os
from contextlib import closing

from flask import Flask, jsonify, request

app = Flask(__name__)

DB_HOST = os.environ.get("DB_HOST")

# In-memory fallback, used when no database is configured (e.g. in tests)
tasks = []
next_id = 1


def get_conn():
    import psycopg2

    return psycopg2.connect(
        host=DB_HOST,
        dbname=os.environ.get("DB_NAME", "tasktracker"),
        user=os.environ.get("DB_USER", "tasktracker"),
        password=os.environ.get("DB_PASSWORD", ""),
    )


def init_db():
    with closing(get_conn()) as conn, conn.cursor() as cur:
        cur.execute(
            "CREATE TABLE IF NOT EXISTS tasks ("
            "id SERIAL PRIMARY KEY, "
            "title TEXT NOT NULL, "
            "done BOOLEAN NOT NULL DEFAULT FALSE)"
        )
        conn.commit()


if DB_HOST:
    init_db()


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/tasks", methods=["GET"])
def list_tasks():
    if DB_HOST:
        with closing(get_conn()) as conn, conn.cursor() as cur:
            cur.execute("SELECT id, title, done FROM tasks ORDER BY id")
            rows = cur.fetchall()
        return jsonify([{"id": r[0], "title": r[1], "done": r[2]} for r in rows])
    return jsonify(tasks)


@app.route("/tasks", methods=["POST"])
def create_task():
    global next_id
    data = request.get_json(silent=True)
    if not data or not data.get("title"):
        return jsonify(error="title is required"), 400

    if DB_HOST:
        with closing(get_conn()) as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, done",
                (data["title"],),
            )
            row = cur.fetchone()
            conn.commit()
        return jsonify({"id": row[0], "title": row[1], "done": row[2]}), 201

    task = {"id": next_id, "title": data["title"], "done": False}
    tasks.append(task)
    next_id += 1
    return jsonify(task), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
