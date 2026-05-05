from flask import Flask, jsonify, redirect, url_for, render_template, request
from flask_login import LoginManager
from extensions import cache
from routes.main_routes import main_bp
from routes.predict_routes import predict_bp
from routes.api_routes import api_bp
from routes.auth_routes import auth_bp
from services.database_service import db_service
from models.user import User
from utils.logger import logger

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'cdss-super-secret-key-99203'
    
    # Initialize Extensions
    cache.init_app(app)
    
    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        try:
            user_data = db_service.get_user_by_id(int(user_id))
            if user_data:
                return User(user_data["id"], user_data["username"])
        except (ValueError, TypeError):
            pass
        return None

    # Register Blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(predict_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(auth_bp)

    def wants_json():
        return request.accept_mimetypes.accept_json and \
               not request.accept_mimetypes.accept_html

    # Global Error Handlers
    @app.errorhandler(404)
    def not_found_error(error):
        logger.warning(f"404 Error: {error}")
        if wants_json() or request.path.startswith('/api'):
            return jsonify({"status": "error", "message": "Resource not found"}), 404
        return render_template("help.html"), 404

    @app.errorhandler(405)
    def method_not_allowed_error(error):
        logger.warning(f"405 Error: {error}")
        if wants_json() or request.path.startswith('/api'):
            return jsonify({"status": "error", "message": "Method not allowed"}), 405
        return redirect(url_for('main.home'))

    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"500 Error: {error}")
        if wants_json() or request.path.startswith('/api'):
            return jsonify({"status": "error", "message": "Internal server error"}), 500
        return "Internal Server Error", 500

    @app.errorhandler(Exception)
    def handle_exception(e):
        logger.exception(f"Unhandled Exception: {e}")
        if wants_json() or request.path.startswith('/api'):
            return jsonify({"status": "error", "message": "An unexpected error occurred"}), 500
        return "An unexpected error occurred", 500

    return app

if __name__ == "__main__":
    app = create_app()
    # Ensure necessary directories exist
    import os
    os.makedirs("prescriptions", exist_ok=True)
    os.makedirs("downloads", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    
    logger.info("CDSS Application starting up...")
    app.run(debug=True)