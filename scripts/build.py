#!/usr/bin/env python3
"""Generate the static site from data/products.json (run by GitHub Actions)."""
import html
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "dist"
DATA = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))
SITE = DATA["site"]
BASE = SITE.get("base", "")

CSS = (
    ":root{--ink:#111827;--muted:#6b7280;--line:#e5e7eb;--brand:#0f766e;--bg:#f9fafb}"
    "*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);"
    "font-family:'Segoe UI',Tahoma,Arial,sans-serif;line-height:1.7}"
    "header,footer{background:#fff;border-color:var(--line);padding:16px 20px}"
    "header{border-bottom:1px solid var(--line)}"
    "footer{border-top:1px solid var(--line);color:var(--muted);font-size:13px}"
    ".wrap{max-width:960px;margin:0 auto}h1{font-size:22px;margin:0}h1 a{color:inherit;text-decoration:none}"
    ".tag{color:var(--muted);font-size:13px}main{padding:24px 0 40px}"
    ".grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}"
    ".card,.hero{background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px}"
    ".card{display:flex;flex-direction:column;gap:8px}.card h2,.hero h2{font-size:18px;margin:0}"
    ".meta{color:var(--muted);font-size:13px}.price{color:var(--brand);font-weight:700}"
    ".badge{align-self:flex-start;background:#ecfdf5;color:#065f46;border-radius:999px;"
    "padding:2px 10px;font-size:12px}"
    ".btn{display:inline-block;background:var(--brand);color:#fff;text-decoration:none;"
    "padding:12px 18px;border-radius:10px;font-weight:700}.btn:hover{background:#115e59}"
    ".disclosure{background:#fffbeb;border:1px solid #fde68a;color:#92400e;border-radius:10px;"
    "padding:12px 14px;font-size:13px;margin:16px 0}"
    ".back{color:var(--brand);text-decoration:none;font-size:14px}ul{padding-inline-start:20px}"
)


def page(title, body, desc, up=""):
    return (
        '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{html.escape(title)}</title>"
        f'<meta name="description" content="{html.escape(desc)}">'
        f"<style>{CSS}</style></head><body><header><div class=\"wrap\">"
        f'<h1><a href="{up}index.html">{html.escape(SITE["title"])}</a></h1>'
        f'<div class="tag">{html.escape(SITE["tagline"])}</div></div></header>'
        f'<main><div class="wrap">{body}</div></main>'
        f'<footer><div class="wrap">{html.escape(SITE["disclosure"])}</div></footer>'
        "</body></html>"
    )


def card(p):
    return (
        f'<article class="card">'
        f'<span class="badge">{html.escape(p.get("badge", p["category"]))}</span>'
        f'<h2>{html.escape(p["title"])}</h2>'
        f'<div class="meta">{html.escape(p["category"])}</div>'
        f'<div class="price">{html.escape(p["price"])}</div>'
        f"<p>{html.escape(p['summary'])}</p>"
        f'<a class="btn" href="{BASE}p/{html.escape(p["id"])}.html">التفاصيل</a>'
        "</article>"
    )


def product(p):
    items = "".join(f"<li>{html.escape(b)}</li>" for b in p.get("bullets", []))
    body = (
        f'<a class="back" href="{BASE}index.html">→ رجوع لكل المنتجات</a>'
        f'<article class="hero">'
        f'<span class="badge">{html.escape(p.get("badge", p["category"]))}</span>'
        f'<h2>{html.escape(p["title"])}</h2>'
        f'<div class="meta">{html.escape(p["category"])} · '
        f'<span class="price">{html.escape(p["price"])}</span></div>'
        f"<p>{html.escape(p['summary'])}</p><ul>{items}</ul>"
        f'<p><a class="btn" href="{html.escape(p["url"])}" '
        'rel="nofollow sponsored noopener" target="_blank">شوف السعر على أمازون</a></p>'
        f'<div class="disclosure">{html.escape(SITE["disclosure"])}</div></article>'
    )
    return page(p["title"], body, p["summary"], up=BASE)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "p").mkdir(parents=True)
    hero = (
        f'<section class="hero"><h2>{html.escape(SITE["title"])}</h2>'
        f'<p>{html.escape(SITE.get("intro", ""))}</p></section>'
        f'<div class="disclosure">{html.escape(SITE["disclosure"])}</div>'
    )
    grid = '<div class="grid">' + "".join(card(p) for p in DATA["products"]) + "</div>"
    (OUT / "index.html").write_text(
        page(SITE["title"], hero + grid, SITE["tagline"]), encoding="utf-8"
    )
    for p in DATA["products"]:
        (OUT / "p" / f"{p['id']}.html").write_text(product(p), encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"built {len(DATA['products'])} product page(s)")


if __name__ == "__main__":
    main()
