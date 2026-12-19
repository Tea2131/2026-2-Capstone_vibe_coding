"""SQLite 연결 관리, 스키마 생성, 데모 데이터 시드."""
import os
import random
import sqlite3
from datetime import date, timedelta

from flask import current_app, g

from .constants import TOTAL_BUDGET_KEY


def get_db():
    """요청(앱 컨텍스트)마다 하나의 DB 연결을 만들어 재사용한다."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row  # 컬럼 이름으로 접근 가능
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app):
    """앱 시작 시 테이블을 만들고, 비어 있으면 데모 데이터를 넣는다."""
    db_path = app.config["DATABASE"]
    if db_path != ":memory:":
        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)

    app.teardown_appcontext(close_db)

    with app.app_context():
        db = get_db()
        with app.open_resource("schema.sql") as f:
            db.executescript(f.read().decode("utf-8"))
        empty = db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 0
        if app.config.get("SEED_DEMO") and empty:
            seed_demo(db)
        db.commit()


def seed_demo(db, today=None):
    """최근 3개월치 대학생 자취생 소비 패턴 데모 데이터를 생성한다."""
    rng = random.Random(42)
    today = today or date.today()
    start = (today.replace(day=1) - timedelta(days=62)).replace(day=1)

    rows = []
    d = start
    while d <= today:
        ds = d.isoformat()
        if d.day == 1:
            rows.append(("income", 500000, "용돈", "부모님 용돈", ds))
            rows.append(("expense", 350000, "주거·통신", "월세", ds))
        if d.day == 10:
            rows.append(("income", rng.choice([380000, 420000, 450000]), "아르바이트", "카페 알바 급여", ds))
        if d.day == 15:
            rows.append(("expense", 55000, "주거·통신", "휴대폰 요금", ds))
        # 거의 매일 식비
        if rng.random() < 0.85:
            rows.append(("expense", rng.randrange(6000, 14000, 500), "식비",
                         rng.choice(["학식", "편의점 도시락", "김밥천국", "배달 치킨", "마라탕"]), ds))
        if rng.random() < 0.45:
            rows.append(("expense", rng.randrange(3000, 7000, 500), "카페·간식",
                         rng.choice(["아메리카노", "라떼", "편의점 간식", "빵집"]), ds))
        if d.weekday() < 5 and rng.random() < 0.7:
            rows.append(("expense", 1500 * rng.choice([1, 2]), "교통", "버스/지하철", ds))
        if rng.random() < 0.05:
            rows.append(("expense", rng.randrange(15000, 45000, 1000), "쇼핑",
                         rng.choice(["옷", "온라인 쇼핑", "운동화 할인"]), ds))
        if rng.random() < 0.07:
            rows.append(("expense", rng.randrange(8000, 30000, 1000), "문화·여가",
                         rng.choice(["영화", "노래방", "PC방", "전시회"]), ds))
        if rng.random() < 0.06:
            rows.append(("expense", rng.randrange(3000, 20000, 500), "생활용품",
                         rng.choice(["세제", "휴지", "다이소"]), ds))
        if rng.random() < 0.02:
            rows.append(("expense", rng.randrange(15000, 35000, 1000), "교육", "전공 교재", ds))
        d += timedelta(days=1)

    db.executemany(
        "INSERT INTO transactions (type, amount, category, memo, date) VALUES (?, ?, ?, ?, ?)",
        rows,
    )
    db.executemany(
        "INSERT OR REPLACE INTO budgets (category, amount) VALUES (?, ?)",
        [(TOTAL_BUDGET_KEY, 1200000), ("식비", 280000), ("카페·간식", 60000),
         ("쇼핑", 80000), ("문화·여가", 60000), ("교통", 50000)],
    )
