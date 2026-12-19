"""README.md → PDF 변환 스크립트 (보고서 제출용).

사용법 (Windows, Edge 또는 Chrome 필요):
    pip install markdown pygments
    python docs/build_pdf.py              # → docs/README.pdf
    python docs/build_pdf.py out.pdf      # 출력 경로 지정
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import markdown
from markdown.extensions.toc import slugify_unicode

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "docs" / "README.pdf"

CSS = """
@page { size: A4; margin: 16mm 15mm; }
body { font-family: Pretendard, 'Malgun Gothic', sans-serif; color: #1f2328; font-size: 10.5pt; line-height: 1.65; }
h1 { font-size: 21pt; border-bottom: 2px solid #0f9d8a; padding-bottom: 6px; }
h2 { font-size: 16pt; border-bottom: 1px solid #d0d7de; padding-bottom: 4px; margin-top: 28px; page-break-after: avoid; }
h3 { font-size: 13pt; margin-top: 22px; color: #0b7d6e; page-break-after: avoid; }
h4 { font-size: 11.5pt; margin-top: 18px; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 9.5pt; page-break-inside: avoid; }
th, td { border: 1px solid #d0d7de; padding: 5px 8px; vertical-align: top; }
th { background: #f0f6f5; }
code { font-family: Consolas, 'D2Coding', monospace; background: #f3f4f6; padding: 1px 4px; border-radius: 4px; font-size: 9pt; }
pre { background: #f6f8fa; border: 1px solid #e1e4e8; border-radius: 6px; padding: 10px 12px; font-size: 8.8pt; line-height: 1.45; overflow: hidden; white-space: pre-wrap; page-break-inside: avoid; }
pre code { background: none; padding: 0; }
img { max-width: 100%; border: 1px solid #e1e4e8; border-radius: 6px; page-break-inside: avoid; }
blockquote { margin: 10px 0; padding: 6px 14px; border-left: 4px solid #0f9d8a; background: #f3faf8; color: #3a4350; }
hr { border: none; border-top: 1px solid #d0d7de; margin: 24px 0; }
a { color: #0969da; text-decoration: none; }
"""


def find_browser():
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    for name in ("msedge", "google-chrome", "chromium", "chrome"):
        if shutil.which(name):
            return shutil.which(name)
    sys.exit("Edge 또는 Chrome을 찾을 수 없습니다.")


def print_pdf(html_path, out_path):
    """Edge/Chrome headless로 HTML을 PDF로 인쇄한다."""
    out_path = Path(out_path)
    if out_path.exists():
        out_path.unlink()
    profile = tempfile.mkdtemp(prefix="pdfprofile", dir=os.environ.get("PDF_PROFILE_DIR"))
    try:
        subprocess.run([
            find_browser(), "--headless=new", "--disable-gpu", "--no-first-run",
            f"--user-data-dir={profile}", "--no-pdf-header-footer",
            "--virtual-time-budget=8000", f"--print-to-pdf={out_path}", Path(html_path).as_uri(),
        ], timeout=180)
        # Edge는 실행 직후 반환하고 백그라운드에서 PDF를 쓰는 경우가 있어 파일 생성을 기다린다
        for _ in range(240):
            if out_path.exists() and out_path.stat().st_size > 0:
                time.sleep(1.5)
                return
            time.sleep(0.5)
        sys.exit("PDF 생성에 실패했습니다.")
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def main():
    md_text = (ROOT / "README.md").read_text(encoding="utf-8")
    body = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
        extension_configs={"toc": {"slugify": slugify_unicode}},
    )
    html = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<style>{CSS}</style></head><body>{body}</body></html>"""

    # 이미지 상대 경로가 맞도록 프로젝트 루트에 임시 HTML 생성
    tmp_html = ROOT / "_readme_print.html"
    tmp_html.write_text(html, encoding="utf-8")
    try:
        print_pdf(tmp_html, OUT)
    finally:
        tmp_html.unlink(missing_ok=True)
    print(f"PDF 생성: {OUT}")


if __name__ == "__main__":
    main()
