from flask import Blueprint, render_template, redirect
from flask_login import login_required, current_user
from services.database_service import db_service

main_bp = Blueprint('main', __name__)

@main_bp.route("/")
@login_required
def home():
    return render_template("index.html")

@main_bp.route("/history")
@login_required
def history():
    return render_template("history.html")

@main_bp.route("/profile")
@login_required
def profile():
    user = db_service.get_user_by_id(current_user.id) or {
        "id": current_user.id,
        "username": current_user.username,
        "created_at": "—",
    }
    return render_template("profile.html", user=user)

@main_bp.route("/settings")
@login_required
def settings():
    return render_template("settings.html")

@main_bp.route("/help")
@login_required
def help_page():
    return render_template("help.html")

@main_bp.route("/tutorial/<topic>")
def tutorial_page(topic):
    topics = {
        "getting-started": {
            "title": "Getting Started",
            "icon": "fa-rocket",
            "description": "Learn the fundamentals of navigating the CDSS platform."
        },
        "using-checker": {
            "title": "Using the Checker",
            "icon": "fa-stethoscope",
            "description": "Master the art of accurate symptom selection for better diagnosis."
        },
        "viewing-history": {
            "title": "Viewing History",
            "icon": "fa-history",
            "description": "Access, manage, and export your previous clinical reports."
        }
    }
    content = topics.get(topic)
    if not content:
        return redirect("/help")
    return render_template("tutorial.html", topic=topic, content=content)
