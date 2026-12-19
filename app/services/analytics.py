"""월별 통계 집계와 규칙 기반 소비 인사이트 생성."""
import calendar
from datetime import date, timedelta

from ..constants import TOTAL_BUDGET_KEY


def month_bounds(month):
    """'2026-12' → ('2026-12-01', '2027-01-01', 31)"""
    year, mon = map(int, month.split("-"))
    days = calendar.monthrange(year, mon)[1]
    nxt = date(year + (mon == 12), mon % 12 + 1, 1)
    return f"{month}-01", nxt.isoformat(), days


def prev_month(month):
    year, mon = map(int, month.split("-"))
    return f"{year - (mon == 1)}-{(mon - 2) % 12 + 1:02d}"


def _totals(db, start, end):
    rows = db.execute(
        "SELECT type, SUM(amount) AS total, COUNT(*) AS cnt FROM transactions "
        "WHERE date >= ? AND date < ? GROUP BY type",
        (start, end),
    ).fetchall()
    out = {"income": 0, "expense": 0, "count": 0}
    for r in rows:
        out[r["type"]] = r["total"]
        out["count"] += r["cnt"]
    return out


def monthly_stats(db, month, today=None):
    today = today or date.today()
    start, end, days = month_bounds(month)
    totals = _totals(db, start, end)

    budgets = {r["category"]: r["amount"] for r in db.execute("SELECT category, amount FROM budgets")}

    cat_rows = db.execute(
        "SELECT category, SUM(amount) AS total, COUNT(*) AS cnt FROM transactions "
        "WHERE type = 'expense' AND date >= ? AND date < ? GROUP BY category ORDER BY total DESC",
        (start, end),
    ).fetchall()
    by_category = [
        {"category": r["category"], "total": r["total"], "count": r["cnt"],
         "budget": budgets.get(r["category"])}
        for r in cat_rows
    ]
    # 예산은 있지만 아직 지출이 없는 카테고리도 보여준다
    spent = {c["category"] for c in by_category}
    for cat, amt in budgets.items():
        if cat != TOTAL_BUDGET_KEY and cat not in spent:
            by_category.append({"category": cat, "total": 0, "count": 0, "budget": amt})

    daily_map = {
        r["date"]: r["total"]
        for r in db.execute(
            "SELECT date, SUM(amount) AS total FROM transactions "
            "WHERE type = 'expense' AND date >= ? AND date < ? GROUP BY date",
            (start, end),
        )
    }
    daily = [{"day": d, "total": daily_map.get(f"{month}-{d:02d}", 0)} for d in range(1, days + 1)]

    total_budget = budgets.get(TOTAL_BUDGET_KEY)
    # 지난달과 비교: 진행 중인 달이면 지난달도 같은 날짜까지만 잘라서 공정하게 비교
    p_start, p_end, p_days = month_bounds(prev_month(month))
    is_current = today.strftime("%Y-%m") == month
    if is_current:
        same_day = date.fromisoformat(f"{prev_month(month)}-{min(today.day, p_days):02d}")
        p_end = (same_day + timedelta(days=1)).isoformat()
    prev = _totals(db, p_start, p_end)

    stats = {
        "month": month,
        "income": totals["income"],
        "expense": totals["expense"],
        "balance": totals["income"] - totals["expense"],
        "count": totals["count"],
        "total_budget": total_budget,
        "budget_usage": round(totals["expense"] / total_budget * 100, 1) if total_budget else None,
        "prev_expense": prev["expense"],
        "prev_is_partial": is_current,
        "by_category": by_category,
        "daily": daily,
    }
    stats["insights"] = build_insights(stats, today)
    return stats


def build_insights(s, today):
    """통계 결과를 사람이 읽기 쉬운 조언 문장으로 바꾼다 (규칙 기반)."""
    tips = []
    month = s["month"]
    _, _, days = month_bounds(month)
    is_current = today.strftime("%Y-%m") == month
    elapsed = today.day if is_current else days

    if s["expense"] == 0:
        return [{"level": "info", "text": "이번 달 지출 기록이 아직 없어요. 첫 지출을 기록해 보세요!"}]

    # 1) 지난달 대비
    if s["prev_expense"]:
        diff = (s["expense"] - s["prev_expense"]) / s["prev_expense"] * 100
        word = "늘었" if diff > 0 else "줄었"
        level = "warn" if diff > 10 else ("good" if diff < 0 else "info")
        period = f"지난달 같은 기간(1~{today.day}일)" if is_current else "지난달"
        tips.append({"level": level,
                     "text": f"{period}보다 지출이 {abs(diff):.0f}% {word}어요."})

    # 2) 가장 큰 지출 카테고리
    spent = [c for c in s["by_category"] if c["total"] > 0]
    if spent:
        top = spent[0]
        share = top["total"] / s["expense"] * 100
        tips.append({"level": "info",
                     "text": f"가장 많이 쓴 곳은 '{top['category']}'으로 전체 지출의 {share:.0f}%예요."})

    # 3) 하루 평균
    tips.append({"level": "info", "text": f"하루 평균 {s['expense'] // max(elapsed, 1):,}원을 쓰고 있어요."})

    # 4) 예산 초과 카테고리
    over = [c["category"] for c in s["by_category"] if c["budget"] and c["total"] > c["budget"]]
    if over:
        tips.append({"level": "warn", "text": f"예산을 넘긴 카테고리: {', '.join(over)}"})

    # 5) 남은 기간 하루 사용 가능 금액
    if s["total_budget"]:
        remain = s["total_budget"] - s["expense"]
        if remain < 0:
            tips.append({"level": "warn", "text": f"총예산을 {-remain:,}원 초과했어요."})
        elif is_current:
            left_days = days - today.day + 1
            tips.append({"level": "good",
                         "text": f"남은 {left_days}일 동안 하루 {remain // left_days:,}원씩 쓰면 예산을 지킬 수 있어요."})
        else:
            tips.append({"level": "good", "text": f"총예산 안에서 {remain:,}원을 아꼈어요."})

    return tips
