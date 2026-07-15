import importlib

try:
    flask_module = importlib.import_module("flask")
    Flask = flask_module.Flask
except ImportError as exc:
    raise ImportError(
        "Flask is required to run this application. Install it with 'pip install Flask' "
        "or install the project dependencies from requirements.txt."
    ) from exc

try:
    flask_login_module = importlib.import_module("flask_login")
    LoginManager = flask_login_module.LoginManager
except ImportError as exc:
    raise ImportError(
        "Flask-Login is required to run this application. Install it with 'pip install Flask-Login' "
        "or install the project dependencies from requirements.txt."
    ) from exc

from config import config_map
from models import db
from models.db_models import User
from models.ml_model import ElectricityEnsembleModel
from utils.weather_service import WeatherService

from routes.main_routes import main_bp
from routes.auth_routes import auth_bp
from routes.prediction_routes import prediction_bp
from routes.analytics_routes import analytics_bp
from routes.reports_routes import reports_bp


def create_app(env="development"):
    app = Flask(__name__)

    config_class = config_map.get(env, config_map["default"])
    app.config.from_object(config_class)
    config_class.init_app_folders()

    # ------------------------------------------------------------
    # Database
    # ------------------------------------------------------------
    db.init_app(app)

    # ------------------------------------------------------------
    # Login Manager
    # ------------------------------------------------------------
    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "info"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # ------------------------------------------------------------
    # Machine Learning Model (loaded once, reused everywhere)
    # ------------------------------------------------------------
    app.config["ML_MODEL"] = ElectricityEnsembleModel(app.config["MODEL_PATH"])

    # ------------------------------------------------------------
    # Weather Service
    # ------------------------------------------------------------
    app.config["WEATHER_SERVICE"] = WeatherService(
        api_key=app.config["WEATHER_API_KEY"],
        base_url=app.config["WEATHER_API_BASE_URL"],
    )

    # ------------------------------------------------------------
    # Register Blueprints
    # ------------------------------------------------------------
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(reports_bp)

    # ------------------------------------------------------------
    # Create Database Tables
    # ------------------------------------------------------------
    with app.app_context():
        db.create_all()

    # ------------------------------------------------------------
    # Template Globals
    # ------------------------------------------------------------
    @app.context_processor
    def inject_globals():
        return {"app_name": "Smart Energy Forecasting Platform"}

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"], host="0.0.0.0", port=5000)
