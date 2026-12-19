"""카테고리별 월 예산 설정 API."""
from flask import Blueprint, jsonify, request

from ..database import get_db
from ..services.validators import ValidationError, validate_budget

bp = Blueprint("budgets", __name__, url_prefix="/api/budgets")


@bp.errorhandler(ValidationError)
def handle_validation(err):
    return jsonify(error=str(err)), 400


@bp.get("")
def list_budgets():
    rows = get_db().execute("SELECT category, amount FROM budgets ORDER BY category").fetchall()
    return jsonify(items=[dict(r) for r in rows])


@bp.put("")
def upsert_budget():
    data = validate_budget(request.get_json(silent=True))
    db = get_db()
    if data["amount"] == 0:  # 0원 = 예산 해제
        db.execute("DELETE FROM budgets WHERE category = ?", (data["category"],))
    else:
        db.execute(
            "INSERT INTO budgets (category, amount) VALUES (:category, :amount) "
            "ON CONFLICT(category) DO UPDATE SET amount = excluded.amount",
            data,
        )
    db.commit()
    return jsonify(data)
