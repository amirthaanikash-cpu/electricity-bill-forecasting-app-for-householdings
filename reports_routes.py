import os
import csv
import io
from datetime import datetime

from flask import (
    Blueprint, render_template, request, current_app, send_file, flash, redirect, url_for
)
from flask_login import login_required, current_user

from models import db
from models.db_models import PredictionHistory, Report
from utils.pdf_generator import build_prediction_report

reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/reports")
@login_required
def reports_page():
    page = request.args.get("page", 1, type=int)
    per_page = current_app.config["REPORTS_PER_PAGE"]

    history_pagination = (
        PredictionHistory.query
        .filter_by(user_id=current_user.id)
        .order_by(PredictionHistory.created_at.desc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )

    past_reports = (
        Report.query
        .filter_by(user_id=current_user.id)
        .order_by(Report.created_at.desc())
        .limit(10)
        .all()
    )

    return render_template(
        "reports.html",
        history=history_pagination.items,
        pagination=history_pagination,
        past_reports=past_reports,
    )


@reports_bp.route("/reports/export/pdf")
@login_required
def export_pdf():
    records = (
        PredictionHistory.query
        .filter_by(user_id=current_user.id)
        .order_by(PredictionHistory.created_at.desc())
        .limit(100)
        .all()
    )

    if not records:
        flash("No prediction history available to export yet.", "error")
        return redirect(url_for("reports.reports_page"))

    file_name = f"energy_report_{current_user.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    output_path = os.path.join(current_app.config["REPORTS_FOLDER"], file_name)

    build_prediction_report(current_user, records, output_path)

    report = Report(
        user_id=current_user.id,
        report_type="pdf",
        file_name=file_name,
        file_path=output_path,
    )
    db.session.add(report)
    db.session.commit()

    return send_file(output_path, as_attachment=True, download_name=file_name)


@reports_bp.route("/reports/export/csv")
@login_required
def export_csv():
    records = (
        PredictionHistory.query
        .filter_by(user_id=current_user.id)
        .order_by(PredictionHistory.created_at.desc())
        .all()
    )

    if not records:
        flash("No prediction history available to export yet.", "error")
        return redirect(url_for("reports.reports_page"))

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Date", "Predicted_kWh", "Confidence_%", "Estimated_Monthly_Bill", "Peak_Load_kW", "Recommendation"])

    for r in records:
        writer.writerow([
            r.created_at.strftime("%Y-%m-%d %H:%M"),
            round(r.predicted_kwh, 2),
            round(r.confidence_score, 2),
            round(r.estimated_monthly_bill, 2) if r.estimated_monthly_bill else "",
            r.peak_load_kw or "",
            r.recommendation or "",
        ])

    file_name = f"energy_history_{current_user.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv"
    output_path = os.path.join(current_app.config["REPORTS_FOLDER"], file_name)
    with open(output_path, "w", newline="") as f:
        f.write(buffer.getvalue())

    report = Report(
        user_id=current_user.id,
        report_type="csv",
        file_name=file_name,
        file_path=output_path,
    )
    db.session.add(report)
    db.session.commit()

    buffer.seek(0)
    return send_file(
        io.BytesIO(buffer.getvalue().encode()),
        mimetype="text/csv",
        as_attachment=True,
        download_name=file_name,
    )
