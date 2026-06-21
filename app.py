from flask import Flask, render_template, request, redirect, url_for, session, send_file
import subprocess
import sys
import os
import pandas as pd

from src.database import create_tables, create_default_user, connect_db

app = Flask(__name__)
app.secret_key = "secret123"

camera_process = None

# Initialize DB
create_tables()
create_default_user()

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE username=? AND password=?",
                       (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session["user"] = username
            return redirect(url_for("dashboard"))
        else:
            return render_template("login.html", error="Invalid Credentials")

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("dashboard.html", status="Idle")


@app.route("/start")
def start_attendance():
    global camera_process

    if camera_process is None:
        camera_process = subprocess.Popen([sys.executable, "src/face_recognition_test.py"])
        status = "Camera Started"
    else:
        status = "Already Running"

    return render_template("dashboard.html", status=status)


@app.route("/stop")
def stop_attendance():
    global camera_process

    if camera_process:
        camera_process.terminate()
        camera_process = None
        status = "Camera Stopped"
    else:
        status = "Not Running"

    return render_template("dashboard.html", status=status)


# ✅ Download full CSV
@app.route("/download")
def download_csv():
    if "user" not in session:
        return redirect(url_for("login"))

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(BASE_DIR, "data", "attendance.csv")

    return send_file(file_path, as_attachment=True)


# ✅ Download by DATE RANGE
@app.route("/download_by_date", methods=["POST"])
def download_by_date():
    if "user" not in session:
        return redirect(url_for("login"))

    start_date = request.form["start_date"]
    end_date = request.form["end_date"]

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(BASE_DIR, "data", "attendance.csv")

    df = pd.read_csv(file_path)

    # Convert Date column
    df["Date"] = pd.to_datetime(df["Date"])

    # Convert input
    start_date = pd.to_datetime(start_date)
    end_date = pd.to_datetime(end_date)

    # Filter
    filtered_df = df[(df["Date"] >= start_date) & (df["Date"] <= end_date)]

    # Save temp file
    filtered_file = os.path.join(BASE_DIR, "data", "filtered_attendance.csv")
    filtered_df.to_csv(filtered_file, index=False)

    return send_file(filtered_file, as_attachment=True)


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)