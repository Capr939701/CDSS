from flask import Blueprint, request
from flask_login import login_required, current_user
from services.model_service import model_service
from services.database_service import db_service
from utils.validators import validate_prediction_input, normalize_symptoms
from utils.helpers import success_response, error_response
from utils.logger import logger

predict_bp = Blueprint('predict', __name__)

@predict_bp.route("/predict", methods=["POST"])
@login_required
def predict():
    try:
        data = request.get_json()
        logger.info("Received prediction request")
        
        # Validate input
        is_valid, error_msg = validate_prediction_input(data)
        if not is_valid:
            logger.warning(f"Prediction validation failed: {error_msg}")
            return error_response(error_msg, 400)

        # Normalize data (convert all to 0/1)
        clean_data = normalize_symptoms(data)

        # Get prediction from service
        result, error = model_service.predict(clean_data)
        if error:
            logger.error(f"Model prediction error: {error}")
            return error_response(f"Model error: {error}", 500)

        # Include symptoms in the result for saving later
        result["symptoms"] = clean_data

        return success_response(result)
        
    except Exception as e:
        logger.exception(f"Internal server error in /predict: {e}")
        return error_response("Internal server error", 500)

@predict_bp.route("/save_prescription", methods=["POST"])
@login_required
def save_prescription():
    try:
        data = request.get_json()
        if not data:
            return error_response("No data provided", 400)

        result = db_service.save_prescription(data, user_id=current_user.id)
        if result["success"]:
            logger.info(f"Prescription saved successfully. ID: {result.get('id')}")
            return success_response(result)
        else:
            logger.error(f"Failed to save prescription: {result.get('error')}")
            return error_response(result.get("error", "Save failed"), 500)
    except Exception as e:
        logger.exception(f"Internal server error in /save_prescription: {e}")
        return error_response(str(e), 500)
