import os
import sqlite3
from flask import Flask, flash, g, redirect, render_template, request, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Templates and instance data belong inside student_data.
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
os.makedirs(INSTANCE_DIR, exist_ok=True)
DATABASE = os.path.join(INSTANCE_DIR, "campus.db")

app = Flask(__name__, template_folder=TEMPLATE_DIR, instance_path=INSTANCE_DIR)
app.secret_key = "ganti-dengan-kunci-rahasia"


def get_db():
    if "db" not in g:
        os.makedirs(INSTANCE_DIR, exist_ok=True)
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    os.makedirs(INSTANCE_DIR, exist_ok=True)
    db = get_db()
    with app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf8"))
    db.commit()


@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    db = get_db()
    if q:
        rows = db.execute(
            "SELECT * FROM students WHERE name LIKE ? ORDER BY name",
            (f"%{q}%",),
        ).fetchall()
    else:
        rows = db.execute("SELECT * FROM students ORDER BY name").fetchall()
    return render_template("index.html", data=rows, q=q)


@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        f = request.form
        student_no = f["student_no"].strip()
        name = f["name"].strip()
        major = f["major"].strip()

        try:
            cohort = int(f["cohort"])
        except (ValueError, KeyError):
            flash("Cohort must be a valid integer.", "error")
            return render_template("form.html", student=None, mode="add"), 400

        db = get_db()
        try:
            db.execute(
                "INSERT INTO students (student_no, name, major, cohort) "
                "VALUES (?, ?, ?, ?)",
                (student_no, name, major, cohort),
            )
            db.commit()
        except sqlite3.IntegrityError:
            db.rollback()
            flash(f"Student number {student_no} already exists.", "error")
            return render_template("form.html", student=None, mode="add"), 400

        flash(f"Student {name} was added.", "success")
        return redirect(url_for("index"))

    return render_template("form.html", student=None, mode="add")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    db = get_db()
    if request.method == "POST":
        f = request.form
        name = f["name"].strip()
        major = f["major"].strip()

        try:
            cohort = int(f["cohort"])
        except (ValueError, KeyError):
            flash("Cohort must be a valid integer.", "error")
            student = db.execute(
                "SELECT * FROM students WHERE id=?", (id,)
            ).fetchone()
            return render_template("form.html", student=student, mode="edit"), 400

        db.execute(
            "UPDATE students SET name=?, major=?, cohort=? WHERE id=?",
            (name, major, cohort, id),
        )
        db.commit()
        flash(f"Student {name} was updated.", "success")
        return redirect(url_for("index"))

    student = db.execute(
        "SELECT * FROM students WHERE id=?", (id,)
    ).fetchone()
    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("index"))

    return render_template("form.html", student=student, mode="edit")


@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    db = get_db()
    student = db.execute(
        "SELECT * FROM students WHERE id=?", (id,)
    ).fetchone()
    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("index"))

    db.execute("DELETE FROM students WHERE id=?", (id,))
    db.commit()
    flash(f"Student {student['name']} was deleted.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)