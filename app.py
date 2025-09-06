from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_bcrypt import Bcrypt
from pymongo import MongoClient
from authlib.integrations.flask_client import OAuth
import os

# =========================
# App Setup
# =========================
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "supersecretkey")  # use env in production
bcrypt = Bcrypt(app)

# =========================
# MongoDB Connection
# =========================
client = MongoClient("mongodb://localhost:27017/")
db = client["portfolio_db"]
users = db["users"]

# =========================
# Google OAuth / OpenID Connect Setup
# =========================
app.config["GOOGLE_CLIENT_ID"] = "770000039073-59k0rre53ccp4ptnjb458ukm73e5hd6k.apps.googleusercontent.com"
app.config["GOOGLE_CLIENT_SECRET"] = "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"

oauth = OAuth(app)
google = oauth.register(
    name="google",
    client_id=app.config["GOOGLE_CLIENT_ID"],
    client_secret=app.config["GOOGLE_CLIENT_SECRET"],
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"},
)

# =========================
# Routes
# =========================

@app.route("/")
def index():
    return render_template("index.html")

# ---------- Signup ----------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        existing_user = users.find_one({"email": email})

        if existing_user:
            flash("Email already exists!", "danger")
            return redirect(url_for("signup"))

        hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")
        users.insert_one({"email": email, "password": hashed_pw})
        flash("Signup successful! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("signup.html")

# ---------- Login ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = users.find_one({"email": email})
        if user and bcrypt.check_password_hash(user["password"], password):
            session["user"] = str(user["_id"])
            session["email"] = user["email"]
            flash("Login successful!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid credentials!", "danger")

    return render_template("login.html")

# ---------- Google Login ----------
@app.route("/login/google")
def google_login():
    redirect_uri = url_for("google_authorize", _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route("/login/google/authorize")
def google_authorize():
    # Fetch token & automatically parse id_token
    token = google.authorize_access_token()
    
    # Authlib automatically provides user info in 'userinfo'
    user_info = token.get("userinfo")
    if not user_info:
        # fallback: fetch from the userinfo endpoint
        user_info = google.get("userinfo").json()

    email = user_info["email"]
    user = users.find_one({"email": email})

    if not user:
        users.insert_one({"email": email, "password": None, "google_id": user_info["sub"]})

    session["user"] = str(user_info["sub"])
    session["email"] = email
    flash("Logged in with Google!", "success")
    return redirect(url_for("dashboard"))


# ---------- Dashboard ----------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
    return render_template("dashboard.html", email=session["email"])

# ---------- Logout ----------
@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))

# =========================
# Run App
# =========================
if __name__ == "__main__":
    app.run(debug=True)
