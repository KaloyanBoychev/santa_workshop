"""Контролер за децата: /children ..."""

from flask import (Blueprint, abort, flash, redirect, render_template,
                   request, url_for)

from controllers import parse_int
from models import workshop

children_bp = Blueprint("children", __name__, url_prefix="/children")


def get_child_or_404(child_id):
    """Намира детето или връща страница 404, ако няма такова."""
    child = workshop.find_child(child_id)
    if child is None:
        abort(404)
    return child


@children_bp.route("/")
def list_children():
    """Списък с всички деца."""
    return render_template("children/list.html", children=workshop.children)


@children_bp.route("/new", methods=["GET", "POST"])
def new_child():
    """Форма за ново дете (GET) и записването му (POST)."""
    if request.method == "POST":
        try:
            child = workshop.add_child(
                request.form.get("name", ""),
                parse_int(request.form.get("age"), "Възраст"),
                request.form.get("city", ""),
            )
            flash(f"{child.name} е добавен(а) в списъка! 🎄", "success")
            return redirect(url_for("children.detail", child_id=child.id))
        except ValueError as error:
            flash(str(error), "error")      # грешката идва от модела
    return render_template("children/new.html", form=request.form)


@children_bp.route("/<int:child_id>")
def detail(child_id):
    """Детайли за едно дете."""
    child = get_child_or_404(child_id)
    return render_template("children/detail.html", child=child)


@children_bp.route("/<int:child_id>/deed", methods=["POST"])
def deed(child_id):
    """Добро (+1) или лошо (-1) дело. Полето type е good или bad."""
    child = get_child_or_404(child_id)
    deed_type = request.form.get("type")
    try:
        workshop.record_deed(child, deed_type)
        if deed_type == "good":
            flash(f"Браво, {child.name}! Доброто дело е записано (+1). ⭐", "success")
        else:
            flash(f"Лошото дело на {child.name} е записано (−1). 😈", "success")
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("children.detail", child_id=child.id))


@children_bp.route("/<int:child_id>/letter", methods=["GET", "POST"])
def letter(child_id):
    """Писмо до Дядо Коледа – детето избира до 3 подаръка от каталога."""
    child = get_child_or_404(child_id)
    if request.method == "POST":
        try:
            count = workshop.write_letter(child, request.form.getlist("gift_ids"))
            flash(f"Писмото е изпратено! Желания: {count}. ✉️", "success")
            return redirect(url_for("children.detail", child_id=child.id))
        except ValueError as error:
            flash(str(error), "error")      # напр. „Не може повече от 3 желания!“
    return render_template("children/letter.html",
                           child=child,
                           gifts=workshop.gifts,
                           max_wishes=child.MAX_WISHES)
