from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..models import Expense

expenses_bp = Blueprint("expenses", __name__)


@expenses_bp.get("/")
@login_required
def list_expenses():
    expenses = (
        Expense.query.filter_by(user_id=current_user.id)
        .order_by(Expense.spent_on.desc(), Expense.id.desc())
        .all()
    )
    return render_template("expenses/list.html", expenses=expenses)


@expenses_bp.get("/new")
@login_required
def new_expense():
    return render_template("expenses/new.html", default_date=date.today().isoformat())


def _parse_amount(value: str) -> Decimal | None:
    try:
        amt = Decimal(value)
        if amt <= 0:
            return None
        return amt.quantize(Decimal("0.01"))
    except (InvalidOperation, TypeError):
        return None


def _parse_date(value: str) -> date | None:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except Exception:
        return None


@expenses_bp.post("/new")
@login_required
def create_expense():
    amount = _parse_amount(request.form.get("amount", ""))
    category = (request.form.get("category") or "").strip()
    description = (request.form.get("description") or "").strip() or None
    spent_on = _parse_date(request.form.get("spent_on", "")) or date.today()

    if not amount or not category:
        flash("Please provide a valid amount and a category.", "danger")
        return redirect(url_for("expenses.new_expense"))

    exp = Expense(
        user_id=current_user.id,
        amount=amount,
        category=category,
        description=description,
        spent_on=spent_on,
    )
    db.session.add(exp)
    db.session.commit()
    flash("Expense added.", "success")
    return redirect(url_for("main.dashboard"))


@expenses_bp.get("/<int:expense_id>/edit")
@login_required
def edit_expense(expense_id: int):
    exp = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    return render_template("expenses/edit.html", expense=exp)


@expenses_bp.post("/<int:expense_id>/edit")
@login_required
def update_expense(expense_id: int):
    exp = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()

    amount = _parse_amount(request.form.get("amount", ""))
    category = (request.form.get("category") or "").strip()
    description = (request.form.get("description") or "").strip() or None
    spent_on = _parse_date(request.form.get("spent_on", "")) or exp.spent_on

    if not amount or not category:
        flash("Please provide a valid amount and a category.", "danger")
        return redirect(url_for("expenses.edit_expense", expense_id=expense_id))

    exp.amount = amount
    exp.category = category
    exp.description = description
    exp.spent_on = spent_on
    db.session.commit()

    flash("Expense updated.", "success")
    return redirect(url_for("expenses.list_expenses"))


@expenses_bp.post("/<int:expense_id>/delete")
@login_required
def delete_expense(expense_id: int):
    exp = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    db.session.delete(exp)
    db.session.commit()
    flash("Expense deleted.", "info")
    return redirect(url_for("expenses.list_expenses"))

