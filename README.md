# 💰 MoneyLog — 자취하는 대학생을 위한 가계부 · 지출 분석 웹 서비스

> 바이브 코딩(AI와 함께하는 개발)으로 만든 Flask + SQLite 기반 가계부 웹 서비스

| 항목 | 내용 |
|---|---|
| 배포 URL | [https://tea213.pythonanywhere.com](https://tea213.pythonanywhere.com) (PythonAnywhere 무료 호스팅, 아래 ※ 참고) |
| GitHub | [https://github.com/Tea2131/2026-2-Capstone_vibe_coding](https://github.com/Tea2131/2026-2-Capstone_vibe_coding) |
| 작성자 | 2023143034 이우진 |
| 개발 기간 | 2026년 12월 |

> ※ 배포 플랫폼 변경 안내: 과제 안내에 따라 Replit 배포를 준비했으나(`.replit` 설정 포함), 2026년 12월 기준 Replit 무료(Starter) 플랜에서는 GitHub 가져오기와 새 앱 생성이 막혀 유료 플랜(Core, 월 20달러) 결제가 필요했다. 그래서 같은 코드를 무료 Python 호스팅인 **PythonAnywhere**에 배포했다. 코드는 수정하지 않았고, Replit 배포 방법은 4.3절에 그대로 남겨 두었다.

![대시보드 메인 화면](docs/images/01-dashboard.jpg)

---

## 목차

1. [서론 — 개발 배경 및 목적](#1-서론--개발-배경-및-목적)
2. [본론 — 서비스 구현 상세](#2-본론--서비스-구현-상세)
3. [결론 — 한계와 향후 보완 사항](#3-결론--한계와-향후-보완-사항)
4. [부록 — 실행 및 배포 방법](#4-부록--실행-및-배포-방법)

---

## 1. 서론 — 개발 배경 및 목적

### 1.1 개발 동기

대학에 입학하며 자취를 시작하면 처음으로 한 달 생활비를 스스로 관리하게 된다. 용돈과 아르바이트 수입은 매달 비슷한데도 월말이 되면 늘 돈이 모자랐고, "도대체 어디에 썼지?"라는 질문에 답하지 못하는 경우가 많았다. 커피 한 잔, 배달 한 번처럼 금액이 작은 지출은 쓸 때는 부담이 없지만 한 달을 모으면 생각보다 큰 금액이 된다.

기존 가계부 앱을 몇 번 써 보았지만 다음과 같은 이유로 오래 쓰지 못했다.

- 금융 계좌·카드 연동, 회원가입, 본인 인증 등 **시작하기 전 단계가 많다.**
- 자산 관리, 투자, 대출, 보험 추천 등 **대학생에게 필요 없는 기능이 너무 많다.**
- 기록은 쌓이는데 **"그래서 이번 달 남은 기간에 얼마를 써도 되는지"** 를 바로 알려주지 않는다.

그래서 "**접속하자마자 기록하고, 이번 달 상황을 한눈에 보고, 남은 기간의 하루 예산까지 알려주는**" 가볍고 단순한 가계부를 직접 만들어 보기로 했다.

### 1.2 유사 서비스 검토

| 구분 | 뱅크샐러드 / 토스 등 금융 앱 | 편한가계부 등 가계부 전용 앱 | 엑셀·메모 앱 | **MoneyLog (본 서비스)** |
|---|---|---|---|---|
| 시작 방법 | 회원가입·본인인증·계좌 연동 | 앱 설치 | 직접 표 만들기 | **웹 접속 즉시 사용** |
| 자동 기록 | ◎ (카드·계좌 연동) | △ (문자 인식 등) | ✕ | ✕ (수동 기록) |
| 기능 범위 | 자산·투자·대출 등 매우 넓음 | 넓음 | 사용자가 직접 구성 | **기록·예산·분석에 집중** |
| 소비 분석 | ◎ | ○ | 수식 직접 작성 | ○ (차트 + 자동 인사이트) |
| 카테고리 예산 | ○ | ○ | 직접 구성 | ○ (진행률 바 + 초과 경고) |
| 대학생 맞춤 | △ | △ | ✕ | **◎ (학식·카페·교통 등 기본 카테고리)** |
| 설치 필요 | 앱 설치 | 앱 설치 | 프로그램 필요 | **브라우저만 있으면 됨 (PC·모바일)** |

**검토 결과**: 금융 앱은 자동 기록이 강력하지만 개인 금융 정보 연동이 부담스럽고 기능이 과하다. 가계부 전용 앱은 기능이 많아 처음 쓰는 사람에게는 복잡하다. MoneyLog는 자동 연동 대신 **"가장 단순한 기록 + 바로 이해되는 분석"** 에 집중해 차별화했다.

### 1.3 대상 사용자와 제공 기능

**대상 사용자**

- 자취·기숙사 생활을 하며 처음으로 생활비를 스스로 관리하는 **대학생**
- 금융 앱 연동 없이 **가볍게 지출만 기록**하고 싶은 사람
- 월말마다 돈이 부족해서 **소비 습관을 점검**하고 싶은 사람

**제공 기능**

| # | 기능 | 설명 |
|---|---|---|
| F1 | 거래 기록 (CRUD) | 수입/지출, 금액, 카테고리, 날짜, 메모를 기록·수정·삭제 |
| F2 | 월별 요약 대시보드 | 이번 달 수입·지출·잔액, 지난달 같은 기간 대비 지출, 총예산 사용률 |
| F3 | 시각화 차트 | 카테고리별 지출 도넛 차트, 일별 지출 막대 차트 |
| F4 | 카테고리별 예산 관리 | 총예산·카테고리 예산 설정, 진행률 바, 80% 주의 / 100% 초과 경고 |
| F5 | 자동 소비 인사이트 | 지난달 대비 증감, 최대 지출 카테고리, 하루 평균, 남은 기간 하루 사용 가능 금액 |
| F6 | 검색·필터 | 수입/지출 구분, 카테고리, 메모 키워드 검색 |
| F7 | CSV 내보내기 | 조회 결과를 엑셀에서 바로 열 수 있는 CSV로 다운로드 |
| F8 | 반응형 화면 | PC와 모바일 브라우저 모두에서 사용 가능 |

---

## 2. 본론 — 서비스 구현 상세

### 2.1 전체 구조

MoneyLog는 **프론트엔드(브라우저) – 백엔드(Flask) – 데이터베이스(SQLite)** 의 3계층 구조이다. 브라우저는 `fetch`로 REST API를 호출하고, 백엔드는 JSON으로 응답한다. 화면은 한 페이지(SPA 형태)에서 API 응답에 따라 다시 그려진다.

![시스템 구조도](docs/images/architecture.png)

**요청 흐름 예시 — 지출 1건 기록하기**

1. 사용자가 폼에 금액·카테고리를 입력하고 **저장** 클릭 → `main.js`가 입력값을 모은다.
2. `api.js`가 `POST /api/transactions`로 JSON을 전송한다.
3. Flask의 `routes/transactions.py`가 요청을 받아 `services/validators.py`로 값을 검증한다.
4. 검증을 통과하면 `database.py`의 연결로 SQLite `transactions` 테이블에 `INSERT` 한다.
5. 응답(201 Created)을 받은 프론트엔드가 `GET /api/stats`, `GET /api/transactions`를 다시 호출해 카드·차트·표를 갱신한다.

### 2.2 기술 스택

| 영역 | 기술 | 사용 이유 |
|---|---|---|
| 언어 | **Python 3.12**, **JavaScript (ES Modules)**, HTML5, CSS3, SQL | 백엔드는 문법이 쉬운 Python, 화면은 표준 웹 기술 |
| 백엔드 프레임워크 | **Flask 3.1** | 가볍고 구조가 단순해 코드 흐름을 이해하기 쉬움. 블루프린트로 기능별 분리 |
| 템플릿 | Jinja2 (Flask 내장) | `index.html`에서 정적 파일 경로 생성 |
| 데이터베이스 | **SQLite** (Python 표준 라이브러리 `sqlite3`) | 별도 DB 서버 설치 없이 파일 하나로 동작 → 배포가 간단 |
| 차트 | **Chart.js 4** (CDN) | 도넛·막대 차트를 몇 줄로 구현 |
| 폰트 / UI | Pretendard, 순수 CSS (Grid/Flex) | 외부 UI 프레임워크 없이 반응형 구현 |
| 운영 서버 | **PythonAnywhere WSGI 서버** (Replit 배포 시 Gunicorn) | Flask 개발 서버 대신 배포용 서버 |
| 테스트 | **pytest** | API 동작 자동 검증 (8개 테스트) |
| 배포 / 협업 | **PythonAnywhere** (무료 호스팅), **GitHub** | 웹에서 바로 배포·공유, 코드 버전 관리 (Replit 배포 설정도 포함) |
| 개발 방식 | **AI 바이브 코딩** (Claude) | 요구사항을 자연어로 설명하고 AI가 작성한 코드를 실행·검토·수정 |

### 2.3 폴더 구조 (기능별 역할)

```text
moneylog/
├── main.py                  # 실행 진입점 (python main.py / gunicorn main:app)
├── requirements.txt         # 의존 패키지 (Flask, gunicorn)
├── .replit                  # Replit 실행·배포 설정
├── app/                     # Flask 애플리케이션 패키지
│   ├── __init__.py          # 앱 팩토리 create_app(): 설정 → DB 초기화 → 블루프린트 등록
│   ├── constants.py         # 카테고리 목록 등 상수
│   ├── schema.sql           # DB 테이블 정의
│   ├── database.py          # [데이터 계층] SQLite 연결, 스키마 생성, 데모 데이터
│   ├── routes/              # [API 계층] URL ↔ 기능 연결 (블루프린트)
│   │   ├── pages.py         #   GET /  (화면), GET /api/categories
│   │   ├── transactions.py  #   거래 CRUD + CSV 내보내기
│   │   ├── budgets.py       #   예산 조회·저장
│   │   └── stats.py         #   월별 통계·인사이트
│   ├── services/            # [비즈니스 로직 계층]
│   │   ├── validators.py    #   입력값 검증
│   │   └── analytics.py     #   월별 집계 + 소비 인사이트 생성
│   ├── templates/
│   │   └── index.html       # [화면] 대시보드 HTML 골격
│   └── static/
│       ├── css/style.css    # [화면] 디자인·반응형 레이아웃
│       └── js/
│           ├── api.js       # [화면] 백엔드 API 호출 함수 모음
│           ├── charts.js    # [화면] Chart.js 차트 그리기
│           └── main.js      # [화면] 상태 관리·이벤트·렌더링
├── tests/test_api.py        # pytest 자동 테스트
└── docs/                    # 보고서용 구조도·스크린샷
```

> **이해 포인트** — 백엔드는 `routes(요청 받기) → services(판단·계산) → database(저장)` 순서로 책임이 나뉜다. 프론트엔드는 `api.js(통신) → main.js(상태·화면) → charts.js(차트)` 로 나뉜다. 기능을 고치고 싶을 때 어느 파일을 열어야 하는지 바로 알 수 있도록 구성했다.

### 2.4 데이터베이스 설계

```sql
-- 수입/지출 거래 내역
CREATE TABLE transactions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    type        TEXT    NOT NULL CHECK (type IN ('income', 'expense')),
    amount      INTEGER NOT NULL CHECK (amount > 0),   -- 원 단위 정수
    category    TEXT    NOT NULL,
    memo        TEXT    NOT NULL DEFAULT '',
    date        TEXT    NOT NULL,                      -- YYYY-MM-DD
    created_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_transactions_date ON transactions (date);

-- 카테고리별 월 예산 ('전체' = 한 달 총예산)
CREATE TABLE budgets (
    category    TEXT    PRIMARY KEY,
    amount      INTEGER NOT NULL CHECK (amount >= 0)
);
```

- 금액은 소수점 오차가 없도록 **정수(원)** 로 저장한다.
- 월별 조회가 가장 많으므로 `date` 컬럼에 **인덱스**를 두었다.
- `CHECK` 제약으로 잘못된 값(음수 금액, 이상한 type)이 DB 단계에서도 막힌다.

### 2.5 REST API 명세

| 메서드 | URL | 설명 | 주요 파라미터 / 본문 |
|---|---|---|---|
| GET | `/` | 대시보드 화면 | – |
| GET | `/api/categories` | 카테고리 목록 | – |
| GET | `/api/transactions` | 거래 목록 조회 | `month`, `type`, `category`, `q` |
| POST | `/api/transactions` | 거래 추가 | `{type, amount, category, date, memo}` |
| PUT | `/api/transactions/<id>` | 거래 수정 | 위와 동일 |
| DELETE | `/api/transactions/<id>` | 거래 삭제 | – |
| GET | `/api/transactions/export.csv` | CSV 내보내기 | 목록 조회와 동일한 필터 |
| GET | `/api/budgets` | 예산 목록 | – |
| PUT | `/api/budgets` | 예산 저장 (0원이면 해제) | `{category, amount}` |
| GET | `/api/stats` | 월별 통계·차트·인사이트 | `month` |
| GET | `/health` | 서버 상태 확인 | – |

잘못된 입력은 `400 Bad Request` 와 `{"error": "금액은 0보다 커야 합니다."}` 같은 한국어 메시지로 응답하며, 프론트엔드는 이 메시지를 폼 아래에 그대로 보여준다.

### 2.6 핵심 기능 상세 (모듈별)

#### ① 거래 기록 · 수정 · 삭제 (F1)

![거래 수정 화면](docs/images/03-edit-mode.jpg)

- **지출/수입 토글**을 바꾸면 카테고리 목록이 자동으로 바뀐다 (지출: 식비·카페·교통… / 수입: 용돈·아르바이트·장학금…).
- 금액 입력 시 `12000 → 12,000` 처럼 **천 단위 쉼표가 자동**으로 들어간다.
- 표에서 **수정**을 누르면 해당 행이 노란색으로 강조되고 폼이 "거래 수정하기" 모드로 바뀐다. **삭제**는 확인 창을 거친다.

| 담당 파일 | 역할 |
|---|---|
| `static/js/main.js` | 폼 제출, 수정 모드 전환(`startEdit`), 삭제 확인 |
| `static/js/api.js` | `createTransaction`, `updateTransaction`, `deleteTransaction` |
| `routes/transactions.py` | `POST`, `PUT`, `DELETE` 엔드포인트 |
| `services/validators.py` | `validate_transaction()` — 타입·카테고리·날짜·금액·메모 길이 검증 |

```python
# services/validators.py (일부) — 서버에서 한 번 더 검증해 잘못된 데이터 저장을 막는다
category = (data.get("category") or "").strip()
if category not in CATEGORIES[tx_type]:
    raise ValidationError(f"'{category}'은(는) 사용할 수 없는 카테고리입니다.")
```

#### ② 월별 요약 대시보드 (F2)

화면 맨 위 4개의 카드가 **수입 / 지출 / 잔액 / 총예산 사용률**을 보여준다. 상단의 `‹ 2026년 12월 ›` 버튼으로 다른 달을 조회할 수 있다.

진행 중인 달은 "지난달 전체"가 아니라 **"지난달 같은 기간(1일～오늘 날짜)"** 과 비교한다. 예를 들어 12월 20일에 보면 11월 1～20일 지출과 비교하므로, 달이 끝나지 않아 지출이 적어 보이는 착시를 막는다.

```python
# services/analytics.py (일부)
if is_current:  # 진행 중인 달이면 지난달도 같은 날짜까지만 잘라서 비교
    same_day = date.fromisoformat(f"{prev_month(month)}-{min(today.day, p_days):02d}")
    p_end = (same_day + timedelta(days=1)).isoformat()
prev = _totals(db, p_start, p_end)
```

#### ③ 시각화 차트 (F3) · 예산 관리 (F4)

![차트와 예산 화면](docs/images/02-charts-budget.jpg)

- **카테고리별 지출 도넛 차트**: 어디에 돈을 가장 많이 썼는지 비율로 보여준다.
- **일별 지출 막대 차트**: 월세처럼 큰 지출이 있는 날, 지출이 몰리는 주간을 파악할 수 있다.
- **카테고리 예산 카드**: 예산 대비 사용액을 진행률 바로 표시한다. **80% 초과 시 주황색, 100% 초과 시 빨간색**으로 바뀌고 "OO원 초과"가 표시된다.
- 예산은 오른쪽 위 입력창에서 카테고리를 고르고 금액을 입력하면 저장되며, **0원을 입력하면 예산이 해제**된다.

| 담당 파일 | 역할 |
|---|---|
| `static/js/charts.js` | `renderCategoryChart`, `renderDailyChart` (Chart.js) |
| `routes/budgets.py` | 예산 저장 — SQLite `ON CONFLICT ... DO UPDATE` 로 있으면 수정, 없으면 추가 |
| `services/analytics.py` | 카테고리별 합계 + 예산 매칭, 1일～말일 일별 합계(지출 없는 날은 0) |

#### ④ 자동 소비 인사이트 (F5)

통계 결과를 **규칙 기반**으로 해석해 문장으로 보여준다. 숫자 표를 해석할 필요 없이 바로 행동으로 옮길 수 있도록 하는 것이 목적이다.

| 규칙 | 예시 문장 | 표시 색 |
|---|---|---|
| 지난달 같은 기간 대비 증감 | "지난달 같은 기간(1～20일)보다 지출이 22% 늘었어요." | 10% 이상 증가 시 주황 |
| 최대 지출 카테고리와 비중 | "가장 많이 쓴 곳은 '주거·통신'으로 전체 지출의 59%예요." | 파랑 |
| 하루 평균 지출 | "하루 평균 34,325원을 쓰고 있어요." | 파랑 |
| 예산 초과 카테고리 | "예산을 넘긴 카테고리: 쇼핑" | 주황 |
| 남은 기간 하루 사용 가능 금액 | "남은 12일 동안 하루 42,791원씩 쓰면 예산을 지킬 수 있어요." | 초록 |

> 가장 실용적인 기능은 마지막 규칙이다. `(총예산 − 이번 달 지출) ÷ 남은 일수` 로 계산해, "오늘 얼마까지 써도 되는지"를 바로 알려준다.

#### ⑤ 검색 · 필터 · CSV 내보내기 (F6, F7)

![검색 필터 화면](docs/images/04-filter-search.jpg)

- 구분(수입/지출), 카테고리, 메모 키워드를 조합해 조회한다. 위 화면은 **지출 + "치킨"** 으로 검색해 이번 달 배달 치킨을 5번 시켰다는 것을 확인한 예시이다.
- 키워드 입력은 0.25초 디바운스(입력이 멈춘 뒤 검색)로 불필요한 요청을 줄였다.
- 서버는 조건에 따라 SQL `WHERE` 절을 동적으로 만들되, 값은 모두 `?` **파라미터 바인딩**으로 넘겨 SQL 인젝션을 막는다.
- **CSV 내보내기**는 현재 필터가 그대로 적용되며, `UTF-8 BOM`을 붙여 엑셀에서 한글이 깨지지 않는다.

#### ⑥ 반응형 화면 (F8)

![모바일 화면](docs/images/05-mobile.jpg)

CSS Grid와 미디어 쿼리(`max-width: 860px`)로 모바일에서는 카드가 2열/1열로 재배치되고, 도넛 차트 범례는 아래쪽으로 이동한다. 별도 앱 설치 없이 휴대폰 브라우저에서 바로 사용할 수 있다.

### 2.7 보안 · 품질 처리

| 항목 | 처리 방법 |
|---|---|
| SQL 인젝션 | 모든 쿼리에 `?` / `:name` 파라미터 바인딩 사용 |
| XSS | 메모 등 사용자 입력을 화면에 넣을 때 `escapeHtml()`로 특수문자 변환 |
| 입력 검증 | 프론트(필수값·숫자) + 백엔드(`validators.py`) + DB(`CHECK` 제약) 3중 검증 |
| 자동 테스트 | `pytest` 8개: 화면 응답, CRUD 전체 흐름, 잘못된 입력 4종, 통계·예산 계산, CSV 형식 |

```text
$ python -m pytest -q
........                                                                 [100%]
8 passed in 0.36s
```

### 2.8 AI와 함께한 개발 과정 (바이브 코딩)

| 단계 | 내가 한 일 | AI가 한 일 |
|---|---|---|
| 1. 기획 | 주제(대학생 가계부)와 대상 사용자 결정 | 기능 목록·화면 구성 제안 |
| 2. 설계 | 기술 스택(Flask + SQLite) 선택 이유 확인 | 폴더 구조, DB 스키마, API 명세 작성 |
| 3. 구현 | 요구사항을 자연어로 설명, 결과 실행 | 백엔드·프론트엔드 코드 작성 |
| 4. 검증 | 브라우저에서 직접 기록·수정·검색 테스트 | pytest 테스트 코드 작성 |
| 5. 개선 | 문제 발견 후 수정 요청 | 버그 수정 |
| 6. 배포 | GitHub 업로드, PythonAnywhere 배포 | 배포 설정(`.replit`, WSGI 파일) 작성 |

**개발 중 발견하고 고친 문제**

- **지난달 비교 착시**: 12월 20일에 12월 지출(20일치)을 11월 전체(30일치)와 비교해 증감률이 실제보다 낮게 나옴 → **지난달 같은 기간까지만 잘라서 비교**하도록 수정.
- **모바일 화면 잘림**: 375px 폭에서 카드가 화면 밖으로 넘침 → CSS Grid 자식에 `min-width: 0` 추가, 차트 범례를 아래로 이동.
- **거래 내역이 너무 길어짐**: 거래가 많아지면 페이지가 지나치게 길어짐 → 표 영역에 최대 높이와 스크롤, 고정 헤더 적용.

---

## 3. 결론 — 한계와 향후 보완 사항

### 3.1 서비스의 한계

1. **회원 기능 없음** — 현재는 한 개의 가계부를 모든 접속자가 함께 사용한다. 실제 서비스가 되려면 로그인과 사용자별 데이터 분리가 필수이다.
2. **무료 호스팅의 제약** — PythonAnywhere 무료 계정은 한 달에 한 번 로그인해 사이트 유지 버튼을 눌러야 하고, 처리 성능과 저장 공간(512MB)이 제한된다. 또 SQLite 파일 하나에 모든 데이터를 저장하므로 동시 사용자가 많아지면 한계가 있다. (빈 DB일 때 데모 데이터를 자동 생성하도록 처리함)
3. **수동 기록** — 카드·계좌 자동 연동이 없어 사용자가 직접 입력해야 한다.
4. **단순한 인사이트** — 정해진 규칙 기반이라 개인의 소비 패턴에 맞춘 깊은 분석은 어렵다.
5. **고정 예산** — 예산이 월별로 따로 저장되지 않아 매달 같은 예산이 적용된다.

### 3.2 향후 보완 사항

| 우선순위 | 보완 내용 | 방법 |
|---|---|---|
| 높음 | 회원가입·로그인, 사용자별 데이터 분리 | Flask-Login, `users` 테이블, `transactions.user_id` 외래키 |
| 높음 | 확장 가능한 저장소 | PostgreSQL·MySQL 등 DB 서버로 전환 (SQLAlchemy 도입) |
| 중간 | 정기 지출 자동 등록 | 월세·통신비처럼 매달 반복되는 항목 템플릿 |
| 중간 | 영수증 사진 인식 | OCR 또는 AI API로 금액·가게명 자동 입력 |
| 중간 | AI 소비 코칭 | LLM API로 월간 소비 리포트 및 절약 팁 생성 |
| 낮음 | 월별 예산·저축 목표 | `budgets` 테이블에 `month` 컬럼 추가, 목표 달성률 표시 |
| 낮음 | PWA | 홈 화면 추가, 오프라인 입력 |

### 3.3 사용자 피드백

> ※ 실제 외부 사용자 피드백은 받지 못해, 개발자 본인이 대상 사용자(자취 대학생) 입장에서 직접 사용해 보고 작성함.

| 관점 | 좋았던 점 | 아쉬운 점 → 개선 방향 |
|---|---|---|
| 기록 편의성 | 회원가입 없이 접속하자마자 기록할 수 있고, 금액에 쉼표가 자동으로 들어가 입력이 편하다. | 휴대폰에서 매번 주소를 입력해야 한다 → PWA로 홈 화면 바로가기 지원 |
| 분석 | "남은 12일 동안 하루 OO원" 문구가 가장 실용적이다. 숫자를 해석하지 않아도 오늘 쓸 수 있는 돈을 알 수 있다. | 월세처럼 큰 고정 지출이 차트를 지배한다 → 고정 지출 제외 보기 옵션 |
| 예산 | 예산 80%를 넘으면 색이 바뀌어 경각심이 생긴다. | 친구와 더치페이한 금액을 나눠 기록하기 어렵다 → 분할 기록 기능 |
| 검색 | "치킨"으로 검색해 보니 한 달에 배달을 생각보다 많이 시켰다는 걸 바로 알 수 있었다. | 로그인이 없어 다른 사람과 데이터가 섞일 수 있다 → 회원 기능 (3.2 참고) |

### 3.4 느낀 점

AI와 함께 개발하면서 코드를 한 줄씩 직접 작성하지 않아도 실제로 동작하는 서비스를 빠르게 만들 수 있었다. 하지만 AI가 만든 코드를 그대로 믿기보다 **직접 실행해 보고, 화면에서 이상한 부분(지난달 비교 착시, 모바일 잘림)을 찾아내 고쳐 달라고 요청하는 과정**이 서비스 완성도를 결정했다. 또한 `routes → services → database` 로 폴더가 나뉘어 있어, 코드를 완벽히 이해하지 못하더라도 "어떤 기능을 고치려면 어느 파일을 봐야 하는지"를 파악할 수 있었다.

---

## 4. 부록 — 실행 및 배포 방법

### 4.1 로컬 실행

```bash
git clone https://github.com/Tea2131/2026-2-Capstone_vibe_coding.git
cd 2026-2-Capstone_vibe_coding
pip install -r requirements.txt
python main.py            # http://localhost:5000
python -m pytest -q       # 테스트 실행 (pytest 설치 필요)
```

### 4.2 PythonAnywhere 배포 (실제 배포 방법)

1. pythonanywhere.com에서 무료(Beginner) 계정을 만든다.
2. **Consoles → Bash** 에서 코드를 받고 패키지를 설치한다.

```bash
git clone https://github.com/Tea2131/2026-2-Capstone_vibe_coding.git moneylog
cd moneylog && pip3.12 install --user -r requirements.txt
```

3. **Web → Add a new web app → Manual configuration → Python 3.12** 로 웹 앱을 만든다.
4. WSGI 설정 파일(`/var/www/<아이디>_pythonanywhere_com_wsgi.py`)을 아래 내용으로 바꾼다.

```python
import sys
path = "/home/<아이디>/moneylog"
if path not in sys.path:
    sys.path.insert(0, path)
from main import app as application
```

5. **Reload** 버튼을 누르면 `https://<아이디>.pythonanywhere.com` 에서 서비스가 열린다.

### 4.3 Replit 배포 (유료 플랜 필요)

1. Replit에서 **Create Repl → Import from GitHub** 로 이 저장소를 가져온다.
2. **Run** 버튼으로 실행해 미리보기에서 동작을 확인한다. (`.replit`의 `run = "python main.py"`)
3. **Deploy → Autoscale** 을 선택하면 `.replit`에 적힌 `gunicorn --bind 0.0.0.0:5000 main:app` 으로 배포된다.
4. 발급된 `https://<이름>.replit.app` 주소를 공유한다.

### 4.4 환경 변수 (선택)

| 이름 | 기본값 | 설명 |
|---|---|---|
| `MONEYLOG_DB` | `data/moneylog.db` | SQLite 파일 경로 |
| `MONEYLOG_SEED_DEMO` | `1` | DB가 비어 있으면 데모 데이터 생성 (`0`이면 끔) |
| `PORT` | `5000` | 개발 서버 포트 |
