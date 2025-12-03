import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret-key"  # needed for flash messages

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "tasks.db")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # so you can do task["title"]
    return conn


def init_db():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            is_done INTEGER NOT NULL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """
    )

    conn.commit()
    conn.close()


@app.route("/")
def index():
    conn = get_db_connection()
    tasks = conn.execute(
        "SELECT * FROM tasks ORDER BY is_done, id DESC"
    ).fetchall()
    conn.close()
    return render_template("index.html", tasks=tasks)


@app.route("/tasks/add", methods=["GET", "POST"])
def add_task():
    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")

        if not title:
            flash("Title is required.", "danger")
            return redirect(url_for("add_task"))

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO tasks (title, description) VALUES (?, ?)",
            (title, description),
        )
        conn.commit()
        conn.close()
        flash("Task added successfully!", "success")
        return redirect(url_for("index"))

    return render_template("add_task.html")


@app.route("/tasks/<int:task_id>/toggle", methods=["POST"])
def toggle_task(task_id):
    conn = get_db_connection()
    cur = conn.cursor()
    task = cur.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()

    if task is None:
        conn.close()
        flash("Task not found.", "danger")
        return redirect(url_for("index"))

    new_status = 0 if task["is_done"] else 1
    cur.execute(
        "UPDATE tasks SET is_done = ? WHERE id = ?",
        (new_status, task_id),
    )
    conn.commit()
    conn.close()
    flash("Task status updated.", "success")
    return redirect(url_for("index"))


@app.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id):
    conn = get_db_connection()
    cur = conn.cursor()
    task = cur.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()

    if task is None:
        conn.close()
        flash("Task not found.", "danger")
        return redirect(url_for("index"))

    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")

        if not title:
            flash("Title is required.", "danger")
            conn.close()
            return redirect(url_for("edit_task", task_id=task_id))

        cur.execute(
            "UPDATE tasks SET title = ?, description = ? WHERE id = ?",
            (title, description, task_id),
        )
        conn.commit()
        conn.close()
        flash("Task updated successfully!", "success")
        return redirect(url_for("index"))

    conn.close()
    return render_template("edit_task.html", task=task)


@app.route("/tasks/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    conn = get_db_connection()
    cur = conn.cursor()
    task = cur.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()

    if task is None:
        conn.close()
        flash("Task not found.", "danger")
        return redirect(url_for("index"))

    cur.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    flash("Task deleted.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
