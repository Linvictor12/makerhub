import sqlite3
import os
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = os.urandom(24)

DATABASE = "makerhub.db"

CHALLENGE = {
    "name": "Spring 2026 MakerHub Grant Competition",
    "deadline": "May 31, 2026",
    "prize": (
        "$5,000 in funding plus a full supply package (3D printer, laser cutter, "
        "and electronics kit) for the top-scoring project. "
        "Runner-up prizes: $2,000 and $1,000 supply vouchers."
    ),
}


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS project_ideas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            club_name TEXT NOT NULL,
            school TEXT NOT NULL,
            project_title TEXT NOT NULL,
            description TEXT NOT NULL,
            estimated_cost REAL NOT NULL,
            estimated_return REAL NOT NULL,
            tools_materials TEXT NOT NULL,
            safety_badge INTEGER NOT NULL DEFAULT 0,
            upvotes INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def roi(row):
    try:
        return round(row["estimated_return"] / row["estimated_cost"], 2)
    except (ZeroDivisionError, TypeError):
        return 0.0


@app.route("/")
def index():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM project_ideas ORDER BY upvotes DESC"
    ).fetchall()
    conn.close()
    entries = [dict(r) | {"roi": roi(r)} for r in rows]
    return render_template("index.html", entries=entries)


@app.route("/submit", methods=["GET", "POST"])
def submit():
    if request.method == "POST":
        club_name = request.form["club_name"].strip()
        school = request.form["school"].strip()
        project_title = request.form["project_title"].strip()
        description = request.form["description"].strip()
        safety_badge = 1 if request.form.get("safety_badge") == "yes" else 0

        errors = []
        try:
            estimated_cost = float(request.form["estimated_cost"])
            if estimated_cost <= 0:
                errors.append("Estimated cost must be greater than zero.")
        except ValueError:
            errors.append("Estimated cost must be a valid number.")
            estimated_cost = None

        try:
            estimated_return = float(request.form["estimated_return"])
            if estimated_return < 0:
                errors.append("Estimated return/impact must be zero or greater.")
        except ValueError:
            errors.append("Estimated return/impact must be a valid number.")
            estimated_return = None

        tools_materials = request.form["tools_materials"].strip()

        if not club_name:
            errors.append("Club/Org name is required.")
        if not school:
            errors.append("School is required.")
        if not project_title:
            errors.append("Project title is required.")
        if not description:
            errors.append("Description is required.")
        if not tools_materials:
            errors.append("Tools/materials are required.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template(
                "submit.html",
                form_data=request.form,
            )

        conn = get_db()
        conn.execute(
            """
            INSERT INTO project_ideas
                (club_name, school, project_title, description,
                 estimated_cost, estimated_return, tools_materials, safety_badge)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                club_name,
                school,
                project_title,
                description,
                estimated_cost,
                estimated_return,
                tools_materials,
                safety_badge,
            ),
        )
        conn.commit()
        conn.close()
        flash("Your project idea has been submitted successfully!", "success")
        return redirect(url_for("index"))

    return render_template("submit.html", form_data={})


@app.route("/upvote/<int:entry_id>", methods=["POST"])
def upvote(entry_id):
    conn = get_db()
    conn.execute(
        "UPDATE project_ideas SET upvotes = upvotes + 1 WHERE id = ?", (entry_id,)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


@app.route("/challenge")
def challenge():
    conn = get_db()
    rows = conn.execute("SELECT * FROM project_ideas").fetchall()
    conn.close()
    entries = sorted(
        [dict(r) | {"roi": roi(r)} for r in rows],
        key=lambda x: x["roi"],
        reverse=True,
    )
    return render_template("challenge.html", challenge=CHALLENGE, entries=entries)


if __name__ == "__main__":
    init_db()
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(debug=debug)
