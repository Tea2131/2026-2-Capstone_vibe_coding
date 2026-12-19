"""월별 통계·인사이트 API (대시보드 데이터)."""
from flask import Blueprint, jsonify, request

from ..database import get_db
from ..services.analytics import monthly_stats
from ..services.validators import ValidationError, validate_month

bp = Blueprint("stats", __name__, url_prefix="/api/stats")


@bp.errorhandler(ValidationError)
def handle_validation(err):
    return jsonify(error=str(err)), 400


@bp.get("")
def stats():
    month = validate_month(request.args.get("month"))
    return jsonify(monthly_stats(get_db(), month))
