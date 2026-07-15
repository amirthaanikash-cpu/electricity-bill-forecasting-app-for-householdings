from flask import Blueprint, render_template, current_app
from flask_login import login_required, current_user

from models.db_models import PredictionHistory

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def landing():
    return render_template("landing.html")


@main_bp.route("/about")
def about():
    ml_model = current_app.config["ML_MODEL"]
    metrics = ml_model.get_model_metrics()
    return render_template("about.html", metrics=metrics)


@main_bp.route("/dashboard")
@login_required
def dashboard():
    ml_model = current_app.config["ML_MODEL"]

    recent_predictions = (
        PredictionHistory.query
        .filter_by(user_id=current_user.id)
        .order_by(PredictionHistory.created_at.desc())
        .limit(5)
        .all()
    )

    latest = recent_predictions[0] if recent_predictions else None
    metrics = ml_model.get_model_metrics()

    return render_template(
        "dashboard.html",
        recent_predictions=recent_predictions,
        latest=latest,
        metrics=metrics,
    )


@main_bp.route("/settings")
@login_required
def settings():
    return render_template("settings.html")
