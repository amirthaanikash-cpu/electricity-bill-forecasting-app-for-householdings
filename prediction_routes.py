import json

from flask import (
    Blueprint, render_template, request, jsonify, current_app, flash, redirect, url_for
)
from flask_login import login_required, current_user

from models import db
from models.db_models import PredictionHistory
from utils.preprocessing import (
    validate_input, estimate_daily_bill, estimate_monthly_bill, estimate_carbon_emission
)
from utils.recommendations import generate_recommendations, detect_anomaly

prediction_bp = Blueprint("prediction", __name__)


@prediction_bp.route("/forecast", methods=["GET"])
@login_required
def forecast_page():
    ml_model = current_app.config["ML_MODEL"]
    categorical_options = ml_model.get_categorical_options()

    weather_service = current_app.config["WEATHER_SERVICE"]
    current_weather = weather_service.get_current_weather(
        float(current_app.config["DEFAULT_LATITUDE"]),
        float(current_app.config["DEFAULT_LONGITUDE"]),
    )

    return render_template(
        "forecast.html",
        categorical_options=categorical_options,
        current_weather=current_weather,
    )


@prediction_bp.route("/forecast", methods=["POST"])
@login_required
def run_forecast():
    ml_model = current_app.config["ML_MODEL"]

    try:
        cleaned_input = validate_input(request.form)
    except ValueError as e:
        flash(str(e), "error")
        return redirect(url_for("prediction.forecast_page"))

    try:
        result = ml_model.predict(cleaned_input)
    except ValueError as e:
        flash(f"Prediction failed: {e}", "error")
        return redirect(url_for("prediction.forecast_page"))

    prediction_kwh = result["prediction_kwh"]
    tariff = cleaned_input["Electricity_Tariff"]

    daily_bill = estimate_daily_bill(prediction_kwh, tariff)
    monthly_bill = estimate_monthly_bill(prediction_kwh, tariff)
    carbon_kg = estimate_carbon_emission(prediction_kwh)

    recommendations = generate_recommendations(cleaned_input, prediction_kwh)

    anomaly = detect_anomaly(
        prediction_kwh,
        cleaned_input["Previous_Day_Consumption_kWh"],
        cleaned_input["Previous_Week_Average_kWh"],
    )

    history_entry = PredictionHistory(
        user_id=current_user.id,
        input_json=json.dumps(cleaned_input),
        predicted_kwh=prediction_kwh,
        confidence_score=result["confidence_score"],
        estimated_monthly_bill=monthly_bill,
        peak_load_kw=cleaned_input.get("Peak_Load_kW"),
        recommendation=recommendations[0] if recommendations else None,
    )
    db.session.add(history_entry)
    db.session.commit()

    return render_template(
        "forecast.html",
        categorical_options=ml_model.get_categorical_options(),
        result=result,
        daily_bill=daily_bill,
        monthly_bill=monthly_bill,
        carbon_kg=carbon_kg,
        recommendations=recommendations,
        anomaly=anomaly,
        submitted_input=cleaned_input,
        current_weather=current_app.config["WEATHER_SERVICE"].get_current_weather(
            float(current_app.config["DEFAULT_LATITUDE"]),
            float(current_app.config["DEFAULT_LONGITUDE"]),
        ),
    )


@prediction_bp.route("/forecast/history")
@login_required
def forecast_history():
    page = request.args.get("page", 1, type=int)
    per_page = current_app.config["PREDICTIONS_PER_PAGE"]

    pagination = (
        PredictionHistory.query
        .filter_by(user_id=current_user.id)
        .order_by(PredictionHistory.created_at.desc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )

    return render_template(
        "reports.html", history=pagination.items, pagination=pagination
    )


@prediction_bp.route("/api/forecast/history.json")
@login_required
def forecast_history_json():
    records = (
        PredictionHistory.query
        .filter_by(user_id=current_user.id)
        .order_by(PredictionHistory.created_at.asc())
        .all()
    )
    return jsonify([r.to_dict() for r in records])
