"""Контролер за каталога с подаръци: /gifts ..."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from controllers import parse_float, parse_int
from models import workshop

gifts_bp = Blueprint("gifts", __name__, url_prefix="/gifts")

# Кое поле от формата е специфично за всеки вид подарък и как се казва.
# Това е само „карта“ на HTML формата – не е бизнес логика.
EXTRA_FIELDS = {
    "Играчка": ("min_age", "Минимална възраст"),
    "Книга": ("pages", "Брой страници"),
    "Сладкиш": ("weight_g", "Тегло (гр.)"),
}


@gifts_bp.route("/")
def list_gifts():
    """Списък с подаръци, по желание филтриран: /gifts?category=Книга"""
    category = request.args.get("category", "")
    sort_by_price = request.args.get("sort") == "price"
    return render_template(
        "gifts/list.html",
        gifts=workshop.list_gifts(category, sort_by_price),
        categories=workshop.CATEGORIES,
        selected=category,
        sort_by_price=sort_by_price,
    )


@gifts_bp.route("/new", methods=["GET", "POST"])
def new_gift():
    """Форма за нов подарък (GET) и записването му (POST)."""
    if request.method == "POST":
        category = request.form.get("category", "")
        try:
            if category not in EXTRA_FIELDS:
                raise ValueError("Изберете вид подарък: играчка, книга или сладкиш.")
            field, label = EXTRA_FIELDS[category]
            gift = workshop.add_gift(
                category,
                request.form.get("name", ""),
                parse_float(request.form.get("price"), "Цена"),
                parse_int(request.form.get(field), label),
            )
            flash(f"Подаръкът „{gift.name}“ е добавен в каталога! 🎁", "success")
            return redirect(url_for("gifts.list_gifts"))
        except ValueError as error:
            flash(str(error), "error")      # грешката идва от модела
    # При грешка показваме формата отново с вече попълнените стойности.
    return render_template("gifts/new.html", form=request.form)
