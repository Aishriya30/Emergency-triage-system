from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd
import pickle
import sqlite3

app = Flask(__name__)
app.secret_key = "er_triage_secret"

model = pickle.load(open("triage_model.pkl", "rb"))
feature_names = ["age", "heart_rate", "bp", "oxygen", "temperature", "pain_score"]

# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("hospital.db")
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )
        user = cur.fetchone()
        conn.close()

        if user:
            session["user"] = username
            return redirect(url_for("index"))
        else:
            error = "Invalid username or password"

    return render_template("login.html", error=error)

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

# ---------- DASHBOARD ----------
@app.route("/", methods=["GET", "POST"])
def index():
    if "user" not in session:
        return redirect(url_for("login"))

    prediction = None
    message = None
    xai = None

    if request.method == "POST":
        age = int(request.form["age"])
        heart_rate = int(request.form["heart_rate"])
        bp = int(request.form["bp"])
        oxygen = float(request.form["oxygen"])
        temperature = float(request.form["temperature"])
        pain_score = int(request.form["pain_score"])

        df = pd.DataFrame([{
            "age": age,
            "heart_rate": heart_rate,
            "bp": bp,
            "oxygen": oxygen,
            "temperature": temperature,
            "pain_score": pain_score
        }])

        prediction = int(model.predict(df)[0])

        if prediction == 1:
            message = "Critical – Immediate medical attention required"
        elif prediction == 2:
            message = "High Priority – Very urgent care needed"
        elif prediction == 3:
            message = "Medium Priority – Needs treatment soon"
        else:
            message = "Low Priority – Non-urgent case"

        # ---- Explainable AI ----
        importances = model.feature_importances_
        xai = sorted(
            zip(feature_names, importances),
            key=lambda x: x[1],
            reverse=True
        )[:3]

        # ---- Store patient ----
        conn = sqlite3.connect("hospital.db")
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO patients
            (age, heart_rate, bp, oxygen, temperature, pain_score, predicted_triage)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            age, heart_rate, bp, oxygen, temperature, pain_score, prediction
        ))
        conn.commit()
        conn.close()

    return render_template(
        "index.html",
        prediction=prediction,
        message=message,
        xai=xai,
        user=session["user"]
    )

# ---------- PATIENT HISTORY + FILTER ----------
@app.route("/patients")
def patients():
    if "user" not in session:
        return redirect(url_for("login"))

    triage = request.args.get("triage")

    conn = sqlite3.connect("hospital.db")
    cur = conn.cursor()

    if triage:
        cur.execute(
            "SELECT * FROM patients WHERE predicted_triage=? ORDER BY visit_time DESC",
            (triage,)
        )
    else:
        cur.execute("SELECT * FROM patients ORDER BY visit_time DESC")

    records = cur.fetchall()
    conn.close()

    return render_template(
        "patients.html",
        records=records,
        user=session["user"],
        triage=triage
    )

if __name__ == "__main__":
    app.run(debug=True)
