#!/usr/bin/env python3
"""src/ 의 화면·자료·그림을 합쳐 index.html 을 만든다.

사용법: python3 build.py          index.html 만들기
        python3 build.py --check  index.html 이 src/ 와 같은지 확인
"""
import base64
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"


def build():
    page = (SRC / "template.html").read_text(encoding="utf-8")
    data = json.loads((SRC / "game.json").read_text(encoding="utf-8"))
    if page.count("__GAME_JSON__") != 1:
        sys.exit("오류: template.html 에 __GAME_JSON__ 자리가 한 번만 있어야 함")
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    for ch in "<>&\u2028\u2029":
        text = text.replace(ch, "\\u%04x" % ord(ch))

    def image(m):
        raw = (SRC / "images" / (m.group(1) + ".png")).read_bytes()
        return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")

    page = re.sub(r"__ASSET_([A-Za-z0-9_]+)__", image, page)
    return page.replace("__GAME_JSON__", text)


def main():
    out = ROOT / "index.html"
    page = build()
    if "--check" in sys.argv[1:]:
        if not out.exists() or out.read_text(encoding="utf-8") != page:
            sys.exit("다름: python3 build.py 를 다시 실행")
        print("같음: index.html 이 src/ 와 일치")
        return
    out.write_text(page, encoding="utf-8")
    print(f"생성: index.html ({len(page.encode('utf-8')):,} bytes)")


if __name__ == "__main__":
    main()
