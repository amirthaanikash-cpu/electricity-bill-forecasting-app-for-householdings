import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Central configuration for the Smart Energy Forecasting Platform.
    All other modules (app.py, routes, ml_model.py, pdf_generator.py)
    read their settings from this class instead of hardcoding values.
    """

    # ------------------------------------------------------------
    # Core Flask Settings
    # ------------------------------------------------------------
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG = os.environ.get("FLASK_DEBUG", "True") == "True"

    # ------------------------------------------------------------
    # Database Settings (SQLite)
    # ------------------------------------------------------------
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'energy_app.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ------------------------------------------------------------
    # Machine Learning Model
    # ------------------------------------------------------------
    MODEL_PATH = os.path.join(BASE_DIR, "trained_model", "electricity_ensemble_model.pkl")

    # ------------------------------------------------------------
    # Dataset (used only if retraining is triggered manually)
    # ------------------------------------------------------------
    DATASET_PATH = os.path.join(
        BASE_DIR, "dataset", "Household_Electricity_Consumption_Dataset.xlsx"
    )

    # ------------------------------------------------------------
    # File Storage Paths
    # ------------------------------------------------------------
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
    REPORTS_FOLDER = os.path.join(BASE_DIR, "reports")

    ALLOWED_UPLOAD_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB max upload size

    # ------------------------------------------------------------
    # Weather Service (OpenWeatherMap-compatible)
    # ------------------------------------------------------------
    WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY", "")
    WEATHER_API_BASE_URL = "https://api.openweathermap.org/data/2.5"
    DEFAULT_LATITUDE = os.environ.get("DEFAULT_LAT", "11.0168")   # Coimbatore default
    DEFAULT_LONGITUDE = os.environ.get("DEFAULT_LON", "76.9558")

    # ------------------------------------------------------------
    # Session Settings
    # ------------------------------------------------------------
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 24 * 7  # 7 days

    # ------------------------------------------------------------
    # Pagination / Misc
    # ------------------------------------------------------------
    PREDICTIONS_PER_PAGE = 10
    REPORTS_PER_PAGE = 10

    @staticmethod
    def init_app_folders():
        """Ensure required runtime folders exist."""
        os.makedirs(os.path.join(BASE_DIR, "trained_model"), exist_ok=True)
        os.makedirs(os.path.join(BASE_DIR, "dataset"), exist_ok=True)
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(Config.REPORTS_FOLDER, exist_ok=True)


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
