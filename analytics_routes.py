import json
from collections import defaultdict

from flask import Blueprint, render_template, jsonify, current_app
from flask_login import login_required, current_user

from models.db_models import PredictionHistory

analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.route("/analytics")
@login_required
def analytics_page():
    ml_model = current_app.config["ML_MODEL"]
    feature_importance = ml_model.get_feature_importance(top_n=10)
    metrics = ml_model.get_model_metrics()
    return render_template(
        "analytics.html", feature_importance=feature_importance, metrics=metrics
    )


@analytics_bp.route("/api/analytics/consumption-trend")
@login_required
def consumption_trend():
    """Daily predicted consumption over time, for the trend line chart."""
    records = (
        PredictionHistory.query
        .filter_by(user_id=current_user.id)
        .order_by(PredictionHistory.created_at.asc())
        .all()
    )

    labels = [r.created_at.strftime("%d %b") for r in records]
    values = [round(r.predicted_kwh, 2) for r in records]

    return jsonify({"labels": labels, "values": values})


@analytics_bp.route("/api/analytics/seasonal")
@login_required
def seasonal_breakdown():
    """Average predicted consumption grouped by the Season field of each stored input."""
    records = PredictionHistory.query.filter_by(user_id=current_user.id).all()

    season_totals = defaultdict(list)
    for r in records:
        try:
            input_data = json.loads(r.input_json)
            season = input_data.get("Season", "Unknown")
            season_totals[season].append(r.predicted_kwh)
        except (json.JSONDecodeError, TypeError):
            continue

    labels = list(season_totals.keys())
    values = [round(sum(v) / len(v), 2) for v in season_totals.values()]

    return jsonify({"labels": labels, "values": values})


@analytics_bp.route("/api/analytics/model-performance")
@login_required
def model_performance():
    ml_model = current_app.config["ML_MODEL"]
    metrics = ml_model.get_model_metrics()
    return jsonify(metrics)


@analytics_bp.route("/api/analytics/feature-importance")
@login_required
def feature_importance_api():
    ml_model = current_app.config["ML_MODEL"]
    return jsonify(ml_model.get_feature_importance(top_n=10))


@analytics_bp.route("/api/analytics/heatmap")
@login_required
def consumption_heatmap():
    """
    Day-of-week x hour-of-day heatmap built from actual prediction
    timestamps and their predicted kWh values (real stored data, not
    simulated) -- shows when the user tends to run forecasts and what
    consumption was predicted at those times.
    """
    records = PredictionHistory.query.filter_by(user_id=current_user.id).all()

    grid = defaultdict(list)  # (day_of_week, hour) -> [kwh, ...]
    for r in records:
        key = (r.created_at.weekday(), r.created_at.hour)
        grid[key].append(r.predicted_kwh)

    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    cells = []
    for (day_idx, hour), values in grid.items():
        cells.append({
            "day": days[day_idx],
            "hour": hour,
            "avg_kwh": round(sum(values) / len(values), 2),
            "count": len(values),
        })

    return jsonify(cells)


@analytics_bp.route("/api/analytics/correlation")
@login_required
def temperature_correlation():
    """Temperature vs predicted consumption scatter, built from stored input_json."""
    records = PredictionHistory.query.filter_by(user_id=current_user.id).all()

    points = []
    for r in records:
        try:
            input_data = json.loads(r.input_json)
            points.append({
                "temperature": input_data.get("Temperature_C"),
                "predicted_kwh": round(r.predicted_kwh, 2),
            })
        except (json.JSONDecodeError, TypeError):
            continue

    return jsonify(points)


@analytics_bp.route("/api/analytics/prediction-vs-actual")
@login_required
def prediction_vs_actual():
    """
    Compares each prediction against the 'Current_Day_Consumption_kWh'
    value the user submitted as input (the closest available actual
    reading at prediction time), for the accuracy visualization.
    """
    records = (
        PredictionHistory.query
        .filter_by(user_id=current_user.id)
        .order_by(PredictionHistory.created_at.asc())
        .all()
    )

    labels, predicted, actual = [], [], []
    for r in records:
        try:
            input_data = json.loads(r.input_json)
        except (json.JSONDecodeError, TypeError):
            continue
        labels.append(r.created_at.strftime("%d %b"))
        predicted.append(round(r.predicted_kwh, 2))
        actual.append(round(input_data.get("Current_Day_Consumption_kWh", 0), 2))

    return jsonify({"labels": labels, "predicted": predicted, "actual": actual})
