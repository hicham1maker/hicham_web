from flask import Flask, render_template, request, redirect, url_for, session
import json, os, hashlib

app = Flask(__name__)
app.secret_key = "secret123"
USERS_FILE = "users.json"

# --- وظائف مساعدة ---
def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# --- تسجيل الدخول ---
@app.route("/", methods=["GET", "POST"])
def login():
    msg = None
    if request.method == "POST":
        username = request.form["username"]
        password = hash_password(request.form["password"])
        users = load_users()
        if username in users and users[username]["password"] == password:
            session["user"] = username
            session["role"] = users[username]["role"]
            return redirect(url_for("dashboard"))
        msg = "Nom d'utilisateur ou mot de passe incorrect"
    return render_template("login.html", msg=msg)

# --- التسجيل ---
@app.route("/register", methods=["GET", "POST"])
def register():
    msg = None
    if request.method == "POST":
        name = request.form["name"]
        username = request.form["username"]
        password = hash_password(request.form["password"])
        users = load_users()
        if username in users:
            msg = "Utilisateur existe déjà"
        else:
            role = "admin" if username == "admin" else "user"
            users[username] = {"name": name, "username": username, "password": password, "role": role}
            save_users(users)
            msg = "Compte créé avec succès!"
            return redirect(url_for("login"))
    return render_template("register.html", msg=msg)

# --- Dashboard ---
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    users = load_users()
    user_data = users.get(session["user"])
    return render_template("dashboard.html", user=user_data)

# --- Profile ---
@app.route("/profile")
def profile():
    if "user" not in session:
        return redirect(url_for("login"))
    users = load_users()
    user_data = users.get(session["user"])
    return render_template("profile.html", user=user_data)

# --- Admin Panel ---
@app.route("/admin")
def admin():
    if "user" not in session or session["role"] != "admin":
        return redirect(url_for("login"))
    users = load_users()
    return render_template("admin.html", users=users)

# --- About ---
@app.route("/about")
def about():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("about.html")

# --- Logout ---
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
