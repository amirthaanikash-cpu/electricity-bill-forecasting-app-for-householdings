from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

from models import db


class User(db.Model, UserMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    household_id = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    predictions = db.relationship(
        "PredictionHistory", backref="user", lazy=True, cascade="all, delete-orphan"
    )
    reports = db.relationship(
        "Report", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "household_id": self.household_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class PredictionHistory(db.Model):
    __tablename__ = "prediction_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    input_json = db.Column(db.Text, nullable=False)
    predicted_kwh = db.Column(db.Float, nullable=False)
    confidence_score = db.Column(db.Float, nullable=False)

    estimated_monthly_bill = db.Column(db.Float, nullable=True)
    peak_load_kw = db.Column(db.Float, nullable=True)
    recommendation = db.Column(db.String(255), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "predicted_kwh": round(self.predicted_kwh, 2),
            "confidence_score": round(self.confidence_score, 2),
            "estimated_monthly_bill": round(self.estimated_monthly_bill, 2)
            if self.estimated_monthly_bill is not None
            else None,
            "peak_load_kw": self.peak_load_kw,
            "recommendation": self.recommendation,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
        }


class Report(db.Model):
    __tablename__ = "reports"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    report_type = db.Column(db.String(20), nullable=False)  # 'pdf' or 'csv'
    file_name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "report_type": self.report_type,
            "file_name": self.file_name,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
        }
