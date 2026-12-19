"""거래 내역 CRUD + CSV 내보내기 API."""
import csv
import io

from flask import Blueprint, Response, jsonify, request

from ..database import get_db
from ..services.analytics import month_bounds
from ..services.validators import ValidationError, validate_month, validate_transaction

bp = Blueprint("transactions", __name__, url_prefix="/api/transactions")


def _row_to_dict(row):
    return {k: row[k] for k in ("id", "type", "amount", "category", "memo", "date")}


def _query_transactions(args):
    month = validate_month(args.get("month"))
    start, end, _ = month_bounds(month)
    sql = "SELECT * FROM transactions WHERE date >= ? AND date < ?"
    params = [start, end]

    if args.get("type") in ("income", "expense"):
        sql += " AND type = ?"
        params.append(args["type"])
    if args.get("category"):
        sql += " AND category = ?"
        params.append(args["category"])
    if args.get("q"):
        sql += " AND memo LIKE ?"
        params.append(f"%{args['q'].strip()}%")

    sql += " ORDER BY date DESC, id DESC"
    return month, get_db().execute(sql, params).fetchall()


@bp.errorhandler(ValidationError)
def handle_validation(err):
    return jsonify(error=str(err)), 400


@bp.get("")
def list_transactions():
    month, rows = _query_transactions(request.args)
    return jsonify(month=month, items=[_row_to_dict(r) for r in rows])


@bp.post("")
def create_transaction():
    data = validate_transaction(request.get_json(silent=True))
    db = get_db()
    cur = db.execute(
        "INSERT INTO transactions (type, amount, category, memo, date) "
        "VALUES (:type, :amount, :category, :memo, :date)",
        data,
    )
    db.commit()
    return jsonify(id=cur.lastrowid, **data), 201


@bp.put("/<int:tx_id>")
def update_transaction(tx_id):
    data = validate_transaction(request.get_json(silent=True))
    db = get_db()
    cur = db.execute(
        "UPDATE transactions SET type=:type, amount=:amount, category=:category, "
        "memo=:memo, date=:date WHERE id=:id",
        {**data, "id": tx_id},
    )
    db.commit()
    if cur.rowcount == 0:
        return jsonify(error="해당 거래를 찾을 수 없습니다."), 404
    return jsonify(id=tx_id, **data)


@bp.delete("/<int:tx_id>")
def delete_transaction(tx_id):
    db = get_db()
    cur = db.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))
    db.commit()
    if cur.rowcount == 0:
        return jsonify(error="해당 거래를 찾을 수 없습니다."), 404
    return "", 204


@bp.get("/export.csv")
def export_csv():
    month, rows = _query_transactions(request.args)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["날짜", "구분", "카테고리", "금액", "메모"])
    for r in rows:
        writer.writerow([r["date"], "수입" if r["type"] == "income" else "지출",
                         r["category"], r["amount"], r["memo"]])
    # utf-8-sig(BOM): 엑셀에서 한글이 깨지지 않도록
    return Response(
        buf.getvalue().encode("utf-8-sig"),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename=moneylog_{month}.csv"},
    )
