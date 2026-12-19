"""화면(HTML) 라우트와 카테고리 메타 API."""
from flask import Blueprint, jsonify, render_template

from ..constants import CATEGORIES, TOTAL_BUDGET_KEY

bp = Blueprint("pages", __name__)


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/api/categories")
def categories():
    return jsonify(categories=CATEGORIES, total_budget_key=TOTAL_BUDGET_KEY)


@bp.get("/health")
def health():
    return jsonify(status="ok")
