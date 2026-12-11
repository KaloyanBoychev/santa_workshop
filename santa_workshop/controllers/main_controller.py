"""Контролер за началната страница и отчета."""

from flask import Blueprint, render_template

from models import workshop

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Начална страница с поздрав, обратно броене и кратко обобщение."""
    return render_template("index.html",
                           days_left=workshop.days_until_christmas(),
                           summary=workshop.summary())


@main_bp.route("/report")
def report():
    """Отчет на работилницата – всичко се пресмята в workshop.report()."""
    return render_template("report.html", report=workshop.report())
