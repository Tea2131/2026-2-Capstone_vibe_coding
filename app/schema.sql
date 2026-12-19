-- MoneyLog 데이터베이스 스키마 (SQLite)

-- 수입/지출 거래 내역
CREATE TABLE IF NOT EXISTS transactions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    type        TEXT    NOT NULL CHECK (type IN ('income', 'expense')),
    amount      INTEGER NOT NULL CHECK (amount > 0),      -- 원 단위 정수
    category    TEXT    NOT NULL,
    memo        TEXT    NOT NULL DEFAULT '',
    date        TEXT    NOT NULL,                         -- YYYY-MM-DD
    created_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions (date);

-- 카테고리별 월 예산 ('전체'는 한 달 총예산)
CREATE TABLE IF NOT EXISTS budgets (
    category    TEXT    PRIMARY KEY,
    amount      INTEGER NOT NULL CHECK (amount >= 0)
);
