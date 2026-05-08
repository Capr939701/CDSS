from flask import Blueprint, request, make_response
from flask_login import login_required, current_user
from extensions import cache
from services.database_service import db_service
from services.prescription_service import PrescriptionService
from utils.helpers import success_response, error_response, time_function
from utils.logger import logger
from datetime import datetime

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route("/status", methods=["GET"])
@login_required
@time_function
def get_status():
    """Returns the operational status of the system."""
    return success_response({
        "status": "online",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "version": "2.5.0-pro"
    })

@api_bp.route("/download_prescription", methods=["GET"])
@login_required
def download_prescription():
    try:
        prediction_id = request.args.get("id")
        if not prediction_id:
            logger.warning("Download attempted without ID.")
            return error_response("Missing ID", 400)
        
        # Fetch from DB (filtered by current user)
        history = db_service.get_history(user_id=current_user.id)
        item = next((x for x in history if str(x["id"]) == str(prediction_id)), None)
        if not item:
            logger.warning(f"Download attempted for non-existent or unauthorized ID: {prediction_id} by User {current_user.id}")
            return error_response("Record not found or access denied", 404)
            
        # Generate PDF bytes
        pdf_content = PrescriptionService.generate_pdf(item)
        
        response = make_response(pdf_content)
        response.headers.set('Content-Type', 'application/pdf')
        response.headers.set('Content-Disposition', 'attachment', filename=f"Official_Prescription_{prediction_id}.pdf")
        logger.info(f"PDF download successful for ID: {prediction_id}")
        return response
    except Exception as e:
        logger.exception(f"Download Error (ID: {prediction_id}): {e}")
        return error_response(str(e), 500)

@api_bp.route("/history", methods=["GET"])
@login_required
@time_function
def get_history():
    try:
        # Only return history for the logged-in user
        history = db_service.get_history(user_id=current_user.id)
        return success_response(history)
    except Exception as e:
        logger.exception(f"History Fetch Error: {e}")
        return error_response(str(e), 500)

@api_bp.route("/history/<int:prediction_id>", methods=["GET"])
@login_required
def get_single_history(prediction_id):
    try:
        # Filter by current user
        history = db_service.get_history(user_id=current_user.id)
        item = next((x for x in history if x["id"] == prediction_id), None)
        if item:
            return success_response(item)
        return error_response("Not found or access denied", 404)
    except Exception as e:
        logger.exception(f"Single History Fetch Error (ID: {prediction_id}): {e}")
        return error_response(str(e), 500)

@api_bp.route("/delete_prescription", methods=["POST"])
@login_required
def delete_prescription():
    prediction_id = None
    try:
        data = request.get_json(silent=True) or {}
        prediction_id = data.get("id")
        if not prediction_id:
            return error_response("Missing ID", 400)
        
        if db_service.delete_prescription(prediction_id, user_id=current_user.id):
            cache.clear()  # Bust all caches so history reloads fresh
            return success_response({"id": prediction_id})
        return error_response("Record not found", 404)
    except Exception as e:
        logger.exception(f"Delete Error (ID: {prediction_id}): {e}")
        return error_response(str(e), 500)

@api_bp.route("/clear_history", methods=["POST"])
@login_required
def clear_history():
    try:
        if db_service.clear_history(user_id=current_user.id):
            cache.clear()  # Bust all caches so history reloads fresh
            return success_response()
        return error_response("Error clearing history", 500)
    except Exception as e:
        logger.exception(f"Clear History Error: {e}")
        return error_response(str(e), 500)

@api_bp.route("/profile", methods=["GET"])
@login_required
@time_function
def get_profile():
    try:
        # We use a custom cache key to avoid cross-user data leaks
        cache_key = f"profile_data_{current_user.id}"
        cached_data = cache.get(cache_key)
        if cached_data:
            return success_response(cached_data)

        # Mock user data combined with stats
        history = db_service.get_history(user_id=current_user.id)
        
        total_predictions = len(history)
        
        disease_counts = {}
        for p in history:
            d = p.get("predicted_disease", "Unknown")
            disease_counts[d] = disease_counts.get(d, 0) + 1
        
        most_checked = max(disease_counts, key=disease_counts.get) if disease_counts else "N/A"

        display_name = (
            getattr(current_user, "username", None) or "Medical User"
        ).strip() or "Medical User"
        profile_data = {
            "name": display_name,
            "role": "Medical Specialist",
            "hospital": "City General Hospital",
            "email": f"{display_name.lower().replace(' ', '.')}@cdss.local",
            "last_login": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "department": "Infectious Diseases",
            "specialization": "Clinical Virology & Internal Medicine",
            "experience": 12,
            "license_id": "MD-99203-CDSS",
            "badges": [
                {"name": "Top Diagnostician", "icon": "fa-trophy", "color": "#f59e0b"},
                {"name": "Quick Responder", "icon": "fa-bolt", "color": "#3b82f6"},
                {"name": "Data Expert", "icon": "fa-brain", "color": "#10b981"},
                {"name": "Safety First", "icon": "fa-shield-halved", "color": "#ef4444"}
            ],
            "streak": 24,
            "stats": {
                "total_predictions": total_predictions,
                "most_common_disease": most_checked,
                "accuracy_score": 98.4,
                "reports_generated": total_predictions
            },
            "recent_activity": [
                {"action": f"Predicted {p.get('predicted_disease')}", "time": p.get('date')}
                for p in history[:5]
            ]
        }
        
        cache.set(cache_key, profile_data, timeout=300)
        return success_response(profile_data)
    except Exception as e:
        logger.exception(f"Profile Fetch Error: {e}")
        return error_response(str(e), 500)

@api_bp.route("/system_info", methods=["GET"])
@login_required
def get_system_info():
    return success_response({
        "version": "2.5.0-pro",
        "model_type": "Random Forest Classifier (Ensemble)",
        "last_update": "2026-04-30",
        "developer": "Ravigovinda (AI Internship Project)",
        "institution": "City Health AI Lab"
    })

