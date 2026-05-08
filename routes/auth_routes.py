from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from services.database_service import db_service
from models.user import User
from utils.logger import logger

auth_bp = Blueprint('auth', __name__)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        user_data = db_service.get_user_by_username(username)
        
        if user_data and check_password_hash(user_data["password_hash"], password):
            user = User(user_data["id"], user_data["username"])
            login_user(user)
            logger.info(f"User logged in: {username}")
            return redirect(url_for("main.home"))
        
        flash("Invalid username or password", "error")
        logger.warning(f"Failed login attempt for: {username}")
        
    return render_template("login.html")

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        
        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return render_template("register.html")
            
        if db_service.get_user_by_username(username):
            flash("Username already exists!", "error")
            return render_template("register.html")
            
        hashed_pw = generate_password_hash(password)
        if db_service.create_user(username, hashed_pw):
            flash("Registration successful! Please login.", "success")
            logger.info(f"New user registered: {username}")
            return redirect(url_for("auth.login"))
        else:
            flash("An error occurred during registration.", "error")
            
    return render_template("register.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    logger.info("User logged out")
    return redirect(url_for("auth.login"))

# For demo purposes: a route to create the initial admin user if none exists
@auth_bp.route("/init-admin")
def init_admin():
    users_to_create = [
        ("JohnDoe", "john123")
    ]
    created = []
    for uname, pword in users_to_create:
        if not db_service.get_user_by_username(uname):
            hashed_pw = generate_password_hash(pword)
            db_service.create_user(uname, hashed_pw)
            created.append(uname)
    
    if created:
        return f"Users created: {', '.join(created)}. Please delete this route in production."
    return "All demo users already exist."
