#!/usr/bin/env python3
"""對 cocktail-site 既有 HTML 冪等注入 App 下載入口，並寫 robots.txt、sitemap.xml。

用法：python3 tools/add_app_download.py <site 根目錄>
不改 app-data/、README.md、.nojekyll、圖片。重跑結果相同。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import app_download as ad  # noqa: E402

STANDALONE = {"privacy.html", "support.html"}


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    rels = ad.list_html(root)
    changed = 0
    for rel in rels:
        p = root / rel
        old = p.read_text(encoding="utf-8")
        new = ad.inject_page(old, rel)
        if rel in STANDALONE:
            new = ad.inject_standalone_css(new)
        if new != old:
            p.write_text(new, encoding="utf-8")
            changed += 1
    css = root / "style.css"
    old = css.read_text(encoding="utf-8")
    new = ad.inject_css(old)
    if new != old:
        css.write_text(new, encoding="utf-8")
    ad.write_seo_files(root)
    print(f"HTML 頁：{len(rels)}，本次有變動：{changed}")


if __name__ == "__main__":
    main()
