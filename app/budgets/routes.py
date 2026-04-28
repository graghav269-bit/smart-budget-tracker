from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..models import MonthlyBudget

budgets_bp = Blueprint("budgets", __name__)

CURRENCY_OPTIONS = {
    "INR": "₹",
    "USD": "$",
    "EUR": "€",
}


def _parse_amount(value: str) -> Decimal | None:
    try:
        amt = Decimal(value)
        if amt < 0:
            return None
        return amt.quantize(Decimal("0.01"))
    except (InvalidOperation, TypeError):
        return None


def _get_budget_currency_code() -> str:
    code = session.get("budget_currency")
    return code if code in CURRENCY_OPTIONS else "INR"


@budgets_bp.get("/")
@login_required
def budget_home():
    today = date.today()
    year, month = today.year, today.month
    budget = MonthlyBudget.query.filter_by(user_id=current_user.id, year=year, month=month).first()
    currency_code = _get_budget_currency_code()
    currency_symbol = CURRENCY_OPTIONS[currency_code]
    return render_template(
        "budgets/current.html",
        year=year,
        month=month,
        budget=budget,
        currency_code=currency_code,
        currency_symbol=currency_symbol,
    )


@budgets_bp.post("/currency")
@login_required
def set_budget_currency():
    code = (request.form.get("currency") or "").strip().upper()
    if code in CURRENCY_OPTIONS:
        session["budget_currency"] = code
    return redirect(url_for("budgets.budget_home"))


@budgets_bp.post("/set")
@login_required
def set_budget():
    today = date.today()
    year, month = today.year, today.month

    amount = _parse_amount(request.form.get("amount", ""))
    if amount is None:
        flash("Please provide a valid budget amount.", "danger")
        return redirect(url_for("budgets.budget_home"))

    budget = MonthlyBudget.query.filter_by(user_id=current_user.id, year=year, month=month).first()
    if budget:
        budget.amount = amount
    else:
        budget = MonthlyBudget(user_id=current_user.id, year=year, month=month, amount=amount)
        db.session.add(budget)

    db.session.commit()
    flash("Monthly budget saved.", "success")
    return redirect(url_for("main.dashboard"))

