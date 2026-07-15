from datetime import datetime


NUMERIC_FIELDS = [
    "Year", "Month", "Week", "Day",
    "Temperature_C", "Humidity_Percentage", "Wind_Speed_kmh",
    "Household_Size", "House_Area_sqft", "Number_of_Rooms",
    "Number_of_AirConditioners", "Number_of_Fans", "Number_of_Refrigerators",
    "Number_of_TVs", "Number_of_WashingMachines", "Electricity_Tariff",
    "Previous_Day_Consumption_kWh", "Previous_Week_Average_kWh",
    "Current_Day_Consumption_kWh", "Daily_Electricity_Bill",
    "Monthly_Estimated_Bill", "Peak_Load_kW", "Energy_Efficiency_Score",
    "Carbon_Emission_kg",
]

CATEGORICAL_FIELDS = [
    "Day_Name", "Weekend", "Holiday", "Season", "Weather_Condition",
    "Solar_Panel", "Battery_Backup", "Peak_Hour", "AI_Saving_Recommendation",
]


def validate_input(raw_form: dict) -> dict:
    """
    Validates and type-casts raw form data (all values arrive as strings
    from an HTML form) before it reaches the model's encode_row().
    Raises ValueError with a clear message on the first invalid field.
    """
    cleaned = {}

    for field in NUMERIC_FIELDS:
        if field not in raw_form or raw_form[field] in (None, ""):
            raise ValueError(f"'{field}' is required.")
        try:
            cleaned[field] = float(raw_form[field])
        except (TypeError, ValueError):
            raise ValueError(f"'{field}' must be a number.")

    for field in CATEGORICAL_FIELDS:
        if field not in raw_form or raw_form[field] in (None, ""):
            raise ValueError(f"'{field}' is required.")
        cleaned[field] = str(raw_form[field])

    return cleaned


def derive_date_fields(date_str: str) -> dict:
    """
    Convenience helper: given a single 'YYYY-MM-DD' date, derives
    Year, Month, Week, Day, Day_Name, Weekend, Holiday(default 'No').
    Used by the dashboard's quick-forecast widget so the user isn't
    forced to calculate calendar fields by hand there; the full
    Forecast form still exposes every field individually as required.
    """
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    day_name = dt.strftime("%A")

    return {
        "Year": dt.year,
        "Month": dt.month,
        "Week": int(dt.strftime("%W")),
        "Day": dt.day,
        "Day_Name": day_name,
        "Weekend": "Yes" if day_name in ("Saturday", "Sunday") else "No",
        "Holiday": "No",
    }


def estimate_daily_bill(kwh: float, tariff_per_unit: float) -> float:
    return round(kwh * tariff_per_unit, 2)


def estimate_monthly_bill(daily_kwh: float, tariff_per_unit: float, days=30) -> float:
    return round(daily_kwh * tariff_per_unit * days, 2)


def estimate_carbon_emission(kwh: float, emission_factor_kg_per_kwh: float = 0.82) -> float:
    """
    Default emission factor (~0.82 kg CO2/kWh) reflects a coal-heavy grid
    mix typical of Indian grid averages; adjust per-region if needed.
    """
    return round(kwh * emission_factor_kg_per_kwh, 2)
