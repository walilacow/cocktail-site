"""cocktail-site：App 下載入口（Smart App Banner、OG、下載列、robots.txt、sitemap.xml）的共用片段。

Tools/WebExport 產生器與 tools/add_app_download.py 後處理腳本都用這裡的函式，兩邊輸出一致。只用標準函式庫。
"""
import html
import re
from pathlib import Path

SITE_BASE = "https://walilacow.github.io/cocktail-site/"
APP_STORE_URL = "https://apps.apple.com/tw/app/id6837874162"
APP_ID = "6837874162"
SITE_NAME = "喵喵愛喝酒"
OG_IMAGE = SITE_BASE + "og-image.png"
OG_W, OG_H = 1200, 630

HEAD_START = "<!-- app-download:head -->"
HEAD_END = "<!-- /app-download:head -->"
BAR_START = "<!-- app-download:bar -->"
BAR_END = "<!-- /app-download:bar -->"
END_START = "<!-- app-download:recipe-end -->"
END_END = "<!-- /app-download:recipe-end -->"
CSS_START = "/* app-download:css */"
CSS_END = "/* /app-download:css */"

BAR_TITLE = "iOS App 喵喵愛喝酒"
BAR_SUB = "152 款酒譜・依捷運路線找酒吧"
RECIPE_END_TITLE = "用 App 收藏這杯酒譜"
RECIPE_END_SUB = "在 iOS App 喵喵愛喝酒裡收藏喜歡的酒譜，也能存自己的創意酒譜。"
BUTTON = "App Store 下載"

APP_CSS = """
.app-dl { background: var(--card); border-bottom: 1px solid var(--line, rgba(128,128,128,.3)); }
.app-dl .in { max-width: 760px; margin: 0 auto; padding: 10px 16px; display: flex; align-items: center; gap: 12px; }
.app-dl img { flex: none; width: 44px; height: 44px; border-radius: 10px; }
.app-dl .txt { flex: 1 1 auto; min-width: 0; line-height: 1.35; }
.app-dl .txt b { display: block; font-size: .98rem; }
.app-dl .txt span { display: block; color: var(--muted); font-size: .84rem; }
.app-dl-btn { flex: none; display: inline-flex; align-items: center; justify-content: center; min-height: 44px; padding: 6px 18px; border-radius: 999px; background: #111; color: #fff; font-weight: 700; font-size: .92rem; text-decoration: none; white-space: nowrap; }
.app-dl-btn:hover, .app-dl-btn:focus-visible { background: #333; }
.app-dl-end { border: 1px solid var(--line, rgba(128,128,128,.3)); border-radius: 14px; margin: 32px 0 8px; }
.app-dl-end .in { max-width: none; padding: 14px 16px; }
@media (prefers-color-scheme: dark) {
  .app-dl-btn { background: #f5f5f7; color: #111; }
  .app-dl-btn:hover, .app-dl-btn:focus-visible { background: #dcdce0; }
}
@media (max-width: 480px) {
  .app-dl .in { flex-wrap: wrap; gap: 10px; }
  .app-dl .txt { flex: 1 1 calc(100% - 56px); }
  .app-dl-btn { flex: 1 1 100%; }
}
"""


def E(s):
    return html.escape(s, quote=True)


def page_url(rel):
    """rel 是相對站根的路徑（posix）。index.html 用資料夾網址。"""
    rel = rel.replace("\\", "/")
    if rel == "index.html":
        return SITE_BASE
    if rel.endswith("/index.html"):
        return SITE_BASE + rel[: -len("index.html")]
    return SITE_BASE + rel


def root_prefix(rel):
    return "../" * rel.replace("\\", "/").count("/")


def _text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def extract_title(doc):
    m = re.search(r"<title>(.*?)</title>", doc, re.S)
    return _text(m.group(1)) if m else SITE_NAME


def extract_desc(doc):
    m = re.search(r'<meta name="description" content="([^"]*)"', doc)
    if m and m.group(1).strip():
        return html.unescape(m.group(1)).strip()
    return extract_title(doc)


def head_block(rel, title, desc):
    url = page_url(rel)
    return "\n".join([
        HEAD_START,
        f'<meta name="apple-itunes-app" content="app-id={APP_ID}">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{E(SITE_NAME)}">',
        f'<meta property="og:title" content="{E(title)}">',
        f'<meta property="og:description" content="{E(desc)}">',
        f'<meta property="og:url" content="{E(url)}">',
        f'<meta property="og:image" content="{E(OG_IMAGE)}">',
        f'<meta property="og:image:width" content="{OG_W}">',
        f'<meta property="og:image:height" content="{OG_H}">',
        f'<meta property="og:image:alt" content="{E(SITE_NAME)} App 圖示">',
        '<meta property="og:locale" content="zh_TW">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<link rel="canonical" href="{E(url)}">',
        HEAD_END,
    ])


def _cta(root, title, sub, extra_class, start, end):
    cls = "app-dl" + (f" {extra_class}" if extra_class else "")
    return "\n".join([
        start,
        f'<aside class="{cls}" aria-label="下載 iOS App">',
        '<div class="in">',
        f'<img src="{root}app-icon.png" alt="" width="44" height="44">',
        f'<p class="txt"><b>{E(title)}</b><span>{E(sub)}</span></p>',
        f'<a class="app-dl-btn" href="{APP_STORE_URL}" aria-label="在 App Store 下載喵喵愛喝酒">{BUTTON}</a>',
        "</div>",
        "</aside>",
        end,
    ])


def bar_block(rel):
    return _cta(root_prefix(rel), BAR_TITLE, BAR_SUB, "", BAR_START, BAR_END)


def recipe_end_block(rel):
    return _cta(root_prefix(rel), RECIPE_END_TITLE, RECIPE_END_SUB, "app-dl-end", END_START, END_END)


def is_recipe_detail(rel):
    rel = rel.replace("\\", "/")
    return rel.startswith("recipes/") and rel.endswith(".html") and rel != "recipes/index.html"


def _strip(doc, start, end):
    """移除 start…end 區塊。插入時區塊前後各有一個換行（見 _place），移除時只拿掉後面那個，保留前面那個。"""
    pat = re.compile(re.escape(start) + r".*?" + re.escape(end) + r"\n?", re.S)
    return pat.sub("", doc)


def _place(doc, anchor, block, before=True):
    """在 anchor 前（或後）插入 block，區塊自成一行：前一行以換行結束，區塊後接換行。"""
    i = doc.find(anchor)
    if i < 0:
        raise ValueError(f"找不到 {anchor}")
    if before:
        j = i
        prefix = "" if (j == 0 or doc[j - 1] == "\n") else "\n"
        return doc[:j] + prefix + block + "\n" + doc[j:]
    j = i + len(anchor)
    suffix = "" if doc[j:j + 1] == "\n" else "\n"
    return doc[:j] + "\n" + block + suffix + doc[j:]


def strip_all(doc):
    for s, e in ((HEAD_START, HEAD_END), (BAR_START, BAR_END), (END_START, END_END)):
        doc = _strip(doc, s, e)
    return doc


def inject_page(doc, rel):
    """冪等：先移除舊的注入區塊，再依目前規則插入。"""
    doc = strip_all(doc)
    title, desc = extract_title(doc), extract_desc(doc)
    doc = _place(doc, "</head>", head_block(rel, title, desc), before=True)
    bar = bar_block(rel)
    if "</header>" in doc:
        doc = _place(doc, "</header>", bar, before=False)
    elif "<main>" in doc:
        doc = _place(doc, "<main>", bar, before=True)
    else:
        raise ValueError(f"{rel}: 找不到 </header> 或 <main>")
    if is_recipe_detail(rel):
        i = doc.rfind("</main>")
        if i < 0:
            raise ValueError(f"{rel}: 找不到 </main>")
        doc = _place(doc[:i] + "\x00" + doc[i:], "\x00", recipe_end_block(rel), before=True).replace("\x00", "", 1)
    return doc


def inject_css(css):
    css = re.sub(r"\n*" + re.escape(CSS_START) + r".*?" + re.escape(CSS_END) + r"\n?", "\n", css, flags=re.S)
    return css.rstrip("\n") + "\n\n" + CSS_START + APP_CSS.rstrip("\n") + "\n" + CSS_END + "\n"


STANDALONE_CSS_START = "  /* app-download:css */"
STANDALONE_CSS_END = "  /* /app-download:css */"


def inject_standalone_css(doc):
    """privacy.html／support.html 的樣式在頁內 <style>。"""
    doc = re.sub(re.escape(STANDALONE_CSS_START) + r".*?" + re.escape(STANDALONE_CSS_END) + r"\n", "", doc, flags=re.S)
    block = STANDALONE_CSS_START + "\n" + "\n".join(("  " + l if l.strip() else l) for l in APP_CSS.strip("\n").split("\n")) + "\n" + STANDALONE_CSS_END + "\n"
    i = doc.find("</style>")
    if i < 0:
        raise ValueError("standalone page: 找不到 </style>")
    return doc[:i] + block + doc[i:]


def list_html(root):
    root = Path(root)
    out = []
    for p in root.rglob("*.html"):
        rel = p.relative_to(root).as_posix()
        if rel.startswith(".git/") or rel.startswith("tools/"):
            continue
        out.append(rel)
    return sorted(out)


def sitemap_xml(rels):
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for rel in sorted(rels, key=page_url):
        lines.append(f"  <url><loc>{E(page_url(rel))}</loc></url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def robots_txt():
    return "User-agent: *\nAllow: /\n\nSitemap: " + SITE_BASE + "sitemap.xml\n"


def write_seo_files(root):
    root = Path(root)
    (root / "robots.txt").write_text(robots_txt(), encoding="utf-8")
    (root / "sitemap.xml").write_text(sitemap_xml(list_html(root)), encoding="utf-8")
