def generate_recommendations(raw_input: dict, prediction_kwh: float) -> list:
    """
    Rule-based energy-saving suggestions layered on top of the model's
    numeric prediction. The model itself already outputs a trained
    'AI_Saving_Recommendation' category as one of its input features
    (from the training data schema) -- these rules add supplementary,
    context-specific tips based on the household profile submitted.
    """
    tips = []

    ac_count = float(raw_input.get("Number_of_AirConditioners", 0))
    peak_hour = str(raw_input.get("Peak_Hour", "No"))
    solar_panel = str(raw_input.get("Solar_Panel", "No"))
    efficiency_score = float(raw_input.get("Energy_Efficiency_Score", 100))
    fridge_count = float(raw_input.get("Number_of_Refrigerators", 0))
    washing_machines = float(raw_input.get("Number_of_WashingMachines", 0))

    if ac_count >= 2 and peak_hour == "Yes":
        tips.append("Reduce AC usage during peak hours and set thermostat above 24°C to cut load significantly.")

    if solar_panel == "No" and prediction_kwh > 15:
        tips.append("Your predicted consumption is high — consider installing solar panels to offset grid dependency.")

    if efficiency_score < 60:
        tips.append("Your household's efficiency score is below average — check appliance seals, wiring, and insulation.")

    if fridge_count > 1:
        tips.append("Check refrigerator settings and door seals — multiple units often waste energy through poor sealing.")

    if washing_machines >= 1 and peak_hour == "Yes":
        tips.append("Shift washing machine cycles to off-peak hours to reduce both cost and grid strain.")

    if not tips:
        tips.append("Your usage pattern looks efficient — maintain current habits and monitor monthly trends.")

    return tips


def detect_anomaly(current_prediction: float, previous_day: float, previous_week_avg: float,
                    threshold_ratio: float = 0.35) -> dict:
    """
    Flags an anomaly when the predicted next-day consumption deviates
    sharply from recent history (previous day and previous week average).
    """
    baseline = (previous_day + previous_week_avg) / 2 if (previous_day or previous_week_avg) else 0

    if baseline <= 0:
        return {"is_anomaly": False, "deviation_percent": 0.0}

    deviation = (current_prediction - baseline) / baseline
    is_anomaly = abs(deviation) >= threshold_ratio

    return {
        "is_anomaly": is_anomaly,
        "deviation_percent": round(deviation * 100, 1),
        "direction": "spike" if deviation > 0 else "drop",
    }
