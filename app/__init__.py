"""Flask 애플리케이션 팩토리.

앱 설정 → DB 초기화 → 블루프린트(기능별 라우트) 등록 순서로 앱을 조립한다.
"""
import os

from flask import Flask, jsonify

from .database import init_db


def create_app(test_config=None):
    app = Flask(__name__)

    default_db = os.path.join(os.path.dirname(app.root_path), "data", "moneylog.db")
    app.config.update(
        DATABASE=os.environ.get("MONEYLOG_DB", default_db),
        SEED_DEMO=os.environ.get("MONEYLOG_SEED_DEMO", "1") == "1",
        JSON_AS_ASCII=False,
    )
    if test_config:
        app.config.update(test_config)
    app.json.ensure_ascii = False

    init_db(app)

    # 기능별 블루프린트 등록
    from .routes.pages import bp as pages_bp
    from .routes.transactions import bp as tx_bp
    from .routes.budgets import bp as budgets_bp
    from .routes.stats import bp as stats_bp

    app.register_blueprint(pages_bp)
    app.register_blueprint(tx_bp)
    app.register_blueprint(budgets_bp)
    app.register_blueprint(stats_bp)

    @app.errorhandler(404)
    def not_found(_e):
        return jsonify(error="요청한 리소스를 찾을 수 없습니다."), 404

    return app
