"""A0 포스터(docs/poster.html) → PDF 변환. 배포 URL·GitHub URL을 QR코드로 넣는다.

사용법:
    pip install "qrcode[pil]" markdown
    python docs/build_poster.py --app https://moneylog.replit.app \
        --github https://github.com/Tea2131/2026-2-Capstone_vibe_coding --who "20261234 홍길동"
    → docs/MoneyLog_A0_poster.pdf
"""
import argparse
import base64
import html
import io
import re
from pathlib import Path

from build_pdf import print_pdf

DOCS = Path(__file__).resolve().parent


def qr_img(url):
    import qrcode

    buf = io.BytesIO()
    qrcode.make(url, border=1).save(buf, format="PNG")
    return f'<img alt="QR" src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}">'


def replace_div(src, elem_id, new_inner):
    """id가 elem_id인 요소의 내용을 new_inner로 바꾼다."""
    pattern = re.compile(rf'(<(\w+)[^>]*id="{elem_id}"[^>]*>)(.*?)(</\2>)', re.S)
    if elem_id.startswith("qr"):  # QR 자리는 div.code 자체를 이미지로 교체
        return re.sub(rf'<div class="code" id="{elem_id}">.*?</div>', new_inner, src, flags=re.S)
    return pattern.sub(lambda m: m.group(1) + new_inner + m.group(4), src)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", help="Replit 배포 URL")
    ap.add_argument("--github", help="GitHub 저장소 URL")
    ap.add_argument("--who", help="학번 / 이름")
    ap.add_argument("--out", default=str(DOCS / "MoneyLog_A0_poster.pdf"))
    args = ap.parse_args()

    src = (DOCS / "poster.html").read_text(encoding="utf-8")
    if args.app:
        src = replace_div(src, "qrApp", qr_img(args.app))
        src = replace_div(src, "urlApp", html.escape(args.app))
    if args.github:
        src = replace_div(src, "qrGit", qr_img(args.github))
        src = replace_div(src, "urlGit", html.escape(args.github))
    if args.who:
        src = replace_div(src, "who", html.escape(args.who))

    tmp = DOCS / "_poster_print.html"  # images/ 상대 경로 유지를 위해 docs 안에 생성
    tmp.write_text(src, encoding="utf-8")
    try:
        print_pdf(tmp, args.out)
    finally:
        tmp.unlink(missing_ok=True)
    print(f"포스터 PDF 생성: {args.out}")


if __name__ == "__main__":
    main()
