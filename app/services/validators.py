"""사용자 입력 검증."""
import re
from datetime import date

from ..constants import CATEGORIES, EXPENSE_CATEGORIES, TOTAL_BUDGET_KEY

MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
MAX_AMOUNT = 1_000_000_000


class ValidationError(ValueError):
    pass


def validate_month(month):
    if not month:
        return date.today().strftime("%Y-%m")
    if not MONTH_RE.match(month):
        raise ValidationError("month는 YYYY-MM 형식이어야 합니다.")
    return month


def _parse_amount(value, allow_zero=False):
    try:
        amount = int(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        raise ValidationError("금액은 숫자로 입력해 주세요.")
    if amount < 0 or (amount == 0 and not allow_zero):
        raise ValidationError("금액은 0보다 커야 합니다.")
    if amount > MAX_AMOUNT:
        raise ValidationError("금액이 너무 큽니다.")
    return amount


def validate_transaction(data):
    """거래 입력 JSON을 검증하고 정규화된 dict를 돌려준다."""
    if not isinstance(data, dict):
        raise ValidationError("JSON 형식의 요청이 필요합니다.")

    tx_type = data.get("type")
    if tx_type not in CATEGORIES:
        raise ValidationError("type은 income 또는 expense여야 합니다.")

    category = (data.get("category") or "").strip()
    if category not in CATEGORIES[tx_type]:
        raise ValidationError(f"'{category}'은(는) 사용할 수 없는 카테고리입니다.")

    raw_date = (data.get("date") or "").strip()
    try:
        date.fromisoformat(raw_date)
    except ValueError:
        raise ValidationError("날짜는 YYYY-MM-DD 형식이어야 합니다.")

    memo = (data.get("memo") or "").strip()
    if len(memo) > 100:
        raise ValidationError("메모는 100자 이내로 입력해 주세요.")

    return {
        "type": tx_type,
        "amount": _parse_amount(data.get("amount")),
        "category": category,
        "memo": memo,
        "date": raw_date,
    }


def validate_budget(data):
    if not isinstance(data, dict):
        raise ValidationError("JSON 형식의 요청이 필요합니다.")
    category = (data.get("category") or "").strip()
    if category != TOTAL_BUDGET_KEY and category not in EXPENSE_CATEGORIES:
        raise ValidationError("예산은 '전체' 또는 지출 카테고리에만 설정할 수 있습니다.")
    return {"category": category, "amount": _parse_amount(data.get("amount"), allow_zero=True)}
