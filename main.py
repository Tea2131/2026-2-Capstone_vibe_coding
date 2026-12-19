"""MoneyLog 실행 진입점.

- 로컬/Replit 개발 실행:  python main.py
- Replit 배포(운영) 실행: gunicorn --bind 0.0.0.0:5000 main:app
"""
import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
