from __future__ import annotations

from datetime import date, timedelta

from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import func

from ..extensions import db
from ..models import Expense, MonthlyBudget

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    return render_template("main/index.html")


@main_bp.get("/dashboard")
@login_required
def dashboard():
    today = date.today()
    year, month = today.year, today.month

    month_start = date(year, month, 1)
    next_month = (month_start.replace(day=28) + timedelta(days=4)).replace(day=1)

    month_filter = (
        Expense.user_id == current_user.id,
        Expense.spent_on >= month_start,
        Expense.spent_on < next_month,
    )

    transactions_count_raw = (
        db.session.query(func.count(Expense.id))
        .filter(*month_filter)
        .scalar()
    )
    transactions_count = int(transactions_count_raw or 0)

    total_spent_raw = (
        db.session.query(func.coalesce(func.sum(Expense.amount), 0))
        .filter(*month_filter)
        .scalar()
    )
    # Numeric columns may return Decimal (esp. MySQL). Normalize for math + template.
    total_spent = float(total_spent_raw or 0)

    budget = (
        MonthlyBudget.query.filter_by(user_id=current_user.id, year=year, month=month).first()
    )
    budget_amount = float(budget.amount) if budget and budget.amount is not None else 0.0
    remaining = float(budget_amount - total_spent)

    recent_expenses = (
        Expense.query.filter(*month_filter)
        .order_by(Expense.spent_on.desc(), Expense.id.desc())
        .limit(8)
        .all()
    )

    category_breakdown_raw = (
        db.session.query(Expense.category, func.sum(Expense.amount))
        .filter(*month_filter)
        .group_by(Expense.category)
        .order_by(func.sum(Expense.amount).desc())
        .all()
    )
    # Ensure JSON-safe values for `tojson` in the template (Chart.js data).
    category_breakdown = [
        (cat or "Others", float(amt or 0)) for (cat, amt) in (category_breakdown_raw or [])
    ]

    return render_template(
        "main/dashboard.html",
        year=year,
        month=month,
        transactions_count=transactions_count,
        total_spent=total_spent,
        budget_amount=budget_amount,
        remaining=remaining,
        recent_expenses=recent_expenses or [],
        category_breakdown=category_breakdown,
    )

