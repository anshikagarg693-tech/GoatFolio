from flask import Flask, render_template, request, redirect, url_for, send_file
import sqlite3
from datetime import datetime
from openpyxl import Workbook

app = Flask(__name__)

DB = "goatfolio.db"

# ---------------- HOME ----------------


@app.route("/")
def home():
    return render_template("index.html")


# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        fullname = request.form["fullname"]
        email = request.form["email"]
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect(DB)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM Users
            WHERE username=? OR email=?
        """, (username, email))

        if cursor.fetchone():
            conn.close()
            return redirect(url_for("login"))

        cursor.execute("""
            INSERT INTO Users(username, email, password)
            VALUES (?, ?, ?)
        """, (username, email, password))

        conn.commit()
        conn.close()

        return redirect(url_for("dashboard"))

    return render_template("signup.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect(DB)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM Users
            WHERE username=? AND password=?
        """, (username, password))

        user = cursor.fetchone()
        conn.close()

        if user:
            return redirect(url_for("dashboard"))

        return render_template("login.html", message="Invalid credentials")

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# ---------------- GOAT MANAGEMENT ----------------
@app.route("/goat-management")
def goat_management():
    return render_template("goat_management.html")


# =========================================================
#                     WEB UI (FLASK PAGES)
# =========================================================

# ---------------- ADD GOAT ----------------
@app.route("/add-goat", methods=["GET", "POST"])
def add_goat():

    if request.method == "POST":

        data = request.form

        conn = sqlite3.connect(DB)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM Goats")
        count = cursor.fetchone()[0] + 1
        goat_id = f"G{count:03d}"

        cursor.execute("""
            INSERT INTO Goats
            (goat_id, breed, gender, dob, father_id, mother_id, source,
             health_problems, vaccinations, seller_details)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            goat_id,
            data["breed"],
            data["gender"],
            data["dob"],
            data.get("father_id", ""),
            data.get("mother_id", ""),
            data["source"],
            data.get("health_problems", ""),
            data.get("vaccinations", ""),
            data.get("seller_details", "")
        ))

        conn.commit()
        conn.close()

        return f"""
        <h1>Goat Added Successfully</h1>
        <h2>{goat_id}</h2>
        <a href="/add-goat">Add Another</a><br>
        <a href="/goat-management">Back</a>
        """

    return render_template("add_goat.html")


# ---------------- SEARCH GOAT ----------------
@app.route("/search-goat", methods=["GET", "POST"])
def search_goat():

    goat = None
    message = ""

    if request.method == "POST":

        goat_id = request.form["goat_id"].strip().upper()

        conn = sqlite3.connect(DB)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM Goats WHERE goat_id=?", (goat_id,))
        goat = cursor.fetchone()

        conn.close()

        if not goat:
            message = "Goat not found"

    return render_template("search_goat.html", goat=goat, message=message)


# ---------------- UPDATE GOAT ----------------
@app.route("/update-goat", methods=["GET", "POST"])
def update_goat():

    goat = None
    message = ""

    if request.method == "POST":

        goat_id = request.form["goat_id"].strip().upper()

        conn = sqlite3.connect(DB)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM Goats WHERE goat_id=?", (goat_id,))
        goat = cursor.fetchone()

        conn.close()

        if not goat:
            message = "Goat not found"

    return render_template("update_goat.html", goat=goat, message=message)


# ---------------- DELETE GOAT ----------------
@app.route("/delete-goat", methods=["GET", "POST"])
def delete_goat():

    goat = None
    message = ""

    if request.method == "POST":

        goat_id = request.form["goat_id"].strip().upper()

        conn = sqlite3.connect(DB)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM Goats WHERE goat_id=?", (goat_id,))
        goat = cursor.fetchone()

        conn.close()

        if not goat:
            message = "Goat not found"

    return render_template("delete_goat.html", goat=goat, message=message)


@app.route("/delete-goat/<goat_id>", methods=["POST"])
def confirm_delete_goat(goat_id):

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM Goats WHERE goat_id=?", (goat_id,))

    conn.commit()
    conn.close()

    return redirect(url_for("goat_management"))


# =========================================================
#                     REST API
# =========================================================

# ---------------- GET ALL GOATS ----------------
@app.route("/api/goats", methods=["GET"])
def api_get_goats():

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM Goats")
    goats = cursor.fetchall()

    conn.close()

    return {"data": goats}


# ---------------- GET SINGLE GOAT ----------------
@app.route("/api/goats/<goat_id>", methods=["GET"])
def api_get_goat(goat_id):

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM Goats WHERE goat_id=?", (goat_id,))
    goat = cursor.fetchone()

    conn.close()

    if goat:
        return {"data": goat}

    return {"message": "Goat not found"}, 404


# ---------------- ADD GOAT (API) ----------------
@app.route("/api/goats", methods=["POST"])
def api_add_goat():

    data = request.json

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM Goats")
    count = cursor.fetchone()[0] + 1
    goat_id = f"G{count:03d}"

    cursor.execute("""
        INSERT INTO Goats
        (goat_id, breed, gender, dob, father_id, mother_id, source,
         health_problems, vaccinations, seller_details)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        goat_id,
        data["breed"],
        data["gender"],
        data["dob"],
        data.get("father_id", ""),
        data.get("mother_id", ""),
        data["source"],
        data.get("health_problems", ""),
        data.get("vaccinations", ""),
        data.get("seller_details", "")
    ))

    conn.commit()
    conn.close()

    return {"message": "Goat added", "goat_id": goat_id}


# ---------------- UPDATE GOAT (API) ----------------
@app.route("/api/goats/<goat_id>", methods=["PUT"])
def api_update_goat(goat_id):

    data = request.json

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE Goats
        SET breed=?, gender=?, dob=?, father_id=?, mother_id=?, source=?,
            health_problems=?, vaccinations=?, seller_details=?
        WHERE goat_id=?
    """, (
        data["breed"],
        data["gender"],
        data["dob"],
        data.get("father_id", ""),
        data.get("mother_id", ""),
        data["source"],
        data.get("health_problems", ""),
        data.get("vaccinations", ""),
        data.get("seller_details", ""),
        goat_id
    ))

    conn.commit()
    conn.close()

    return {"message": "Goat updated successfully"}


# ---------------- DELETE GOAT (API) ----------------
@app.route("/api/goats/<goat_id>", methods=["DELETE"])
def api_delete_goat(goat_id):

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM Goats WHERE goat_id=?", (goat_id,))

    conn.commit()
    conn.close()

    return {"message": "Goat deleted"}


# =========================================================
#               GROWTH & MATURITY MODULE
# =========================================================
@app.route("/growth-maturity")
def growth_maturity():

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("SELECT goat_id, dob, breed FROM Goats")
    goats = cursor.fetchall()

    conn.close()

    result = []

    MATURITY_AGE = 12  # months (you can change this)

    for g in goats:

        try:
            dob = datetime.strptime(g[1], "%Y-%m-%d")
        except:
            continue

        age_months = (datetime.now() - dob).days // 30

        # ---------------- Maturity Check ----------------
        if age_months >= MATURITY_AGE:
            status = "Mature 🟢"
            remaining = 0
        else:
            status = "Immature 🟡"
            remaining = MATURITY_AGE - age_months

        result.append({
            "goat_id": g[0],
            "breed": g[2],
            "age_months": age_months,
            "status": status,
            "maturity_age": MATURITY_AGE,
            "remaining_months": remaining
        })

    return render_template("growth_maturity.html", goats=result)


# ---------------- RUN APP ----------------
@app.route("/export-goat/<goat_id>")
def export_goat(goat_id):

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM Goats WHERE goat_id=?", (goat_id,))
    goat = cursor.fetchone()

    conn.close()

    if not goat:
        return "Goat not found"

    wb = Workbook()
    ws = wb.active
    ws.title = "Goat Details"

    headers = [
        "Goat ID",
        "Breed",
        "Gender",
        "DOB",
        "Father ID",
        "Mother ID",
        "Source",
        "Health Problems",
        "Vaccinations",
        "Seller Details"
    ]

    values = [
        goat[1],  # Goat ID
        goat[2],  # Breed
        goat[3],  # Gender
        goat[4],  # DOB
        goat[5],  # Father ID
        goat[6],  # Mother ID
        goat[7],  # Source
        goat[8],  # Health Problems
        goat[9],  # Vaccinations
        goat[10]  # Seller Details
    ]

    ws.append(headers)
    ws.append(values)

    filename = f"{goat_id}.xlsx"
    wb.save(filename)

    return send_file(
        filename,
        as_attachment=True,
        download_name=filename
    )


if __name__ == "__main__":
    app.run(debug=True, port=5001)
