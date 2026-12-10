#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Writes the Laterwise blog: /laterwise/blog/ in English, Simplified Chinese, Japanese and German.

    python3 i18n/render_laterwise_blog.py      (also run by build.py)

Each post's copy, in every language, lives in its own lw_blog_*.py file as a POST dict; the
bodies are hand-written HTML. This script adds everything around them: the <head> (title,
description, canonical, hreflang alternates, Open Graph, BlogPosting JSON-LD), the Laterwise
header with a language menu, the article header, a closing App Store note and the footer, plus
an index page per language. The pages are plain static HTML; this script is authoring tooling
only (i18n/ is not deployed).

The posts are also the articles shown in Laterwise's App Store screenshots and previews, so
they're written to read well in the app's Reader: one <article>, a real <h1>, author and
dates in the page's own data.
"""
import datetime
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

from lw_blog_kyoto import POST as KYOTO
from lw_blog_30day import POST as THIRTY_DAY
from lw_blog_read import POST as READING

# Index order: newest first.
POSTS = [READING, THIRTY_DAY, KYOTO]

SITE = "https://www.veloworkspaces.com"
BASE = "/laterwise/blog/"
STORE = "https://apps.apple.com/app/laterwise-read-later-remind/id6822739724"
AUTHOR = "Gaoliang Luo"

# code (folder), html lang / hreflang, folder segment, menu label
LANGS = [
    ("en", "en", "", "English"),
    ("zh-hans", "zh-Hans", "zh-hans/", "简体中文"),
    ("ja", "ja", "ja/", "日本語"),
    ("de", "de", "de/", "Deutsch"),
]

UI = {
    "en": {
        "brand": "Laterwise",
        "pricing": "Pricing", "support": "Support", "privacy": "Privacy", "blog": "Blog",
        "download": "Download", "skip": "Skip to content", "all": "← All articles",
        "by": "By", "published": "Published", "updated": "Updated", "min": "{n} min read",
        "language": "Language",
        "index_title": "Laterwise Blog: Reading, Saving and Travel",
        "index_description": "Short, practical articles on reading what you save, buying at the right price and planning trips, from the maker of Laterwise.",
        "index_h1": "Save less, use more.",
        "index_lede": "Short, practical articles on reading what you save, buying at the right price and planning trips well.",
        "cta_title": "Saved it? Laterwise brings it back.",
        "cta_body": "Laterwise keeps articles to read offline with your highlights, watches prices for you and reminds you before you go. No account; free to start on iPhone, iPad and Mac.",
        "cta_button": "Get Laterwise on the App Store",
    },
    "zh-hans": {
        "brand": "留一手",
        "pricing": "价格", "support": "支持", "privacy": "隐私", "blog": "博客",
        "download": "获取", "skip": "跳到正文", "all": "← 全部文章",
        "by": "作者：", "published": "发布于", "updated": "更新于", "min": "阅读约 {n} 分钟",
        "language": "语言",
        "index_title": "留一手博客：阅读、收藏与旅行",
        "index_description": "关于读完收藏的文章、在合适的价格买东西、把旅行安排好的简短实用文章，来自留一手的开发者。",
        "index_h1": "少收藏，多用上。",
        "index_lede": "关于读完收藏的文章、在合适的价格买东西、把旅行安排好的简短实用文章。",
        "cta_title": "收藏了？留一手会在合适的时候提醒你。",
        "cta_body": "留一手可以离线阅读收藏的文章并保留你的标注，替你盯着价格，出发前提醒你。无需账号，可免费使用，支持 iPhone、iPad 和 Mac。",
        "cta_button": "在 App Store 获取留一手",
    },
    "ja": {
        "brand": "あとで使う",
        "pricing": "料金", "support": "サポート", "privacy": "プライバシー", "blog": "ブログ",
        "download": "入手", "skip": "本文へ移動", "all": "← すべての記事",
        "by": "著者：", "published": "公開", "updated": "更新", "min": "約{n}分で読めます",
        "language": "言語",
        "index_title": "あとで使う ブログ：読む・保存する・旅する",
        "index_description": "保存した記事を読み切るコツ、いい値段で買うコツ、旅の準備のコツ。あとで使うの開発者による短く実用的な記事です。",
        "index_h1": "保存するだけで、終わらせない。",
        "index_lede": "保存した記事を読み切るコツ、いい値段で買うコツ、旅の準備のコツを短くまとめています。",
        "cta_title": "保存したら、あとで使うがちょうどいい時に戻してくれます。",
        "cta_body": "あとで使うは、記事をハイライトごとオフラインで読めるように保存し、価格を見張り、出発前に知らせます。アカウント不要。iPhone・iPad・Mac で無料で始められます。",
        "cta_button": "App Store であとで使うを入手",
    },
    "de": {
        "brand": "Laterwise",
        "pricing": "Preise", "support": "Support", "privacy": "Datenschutz", "blog": "Blog",
        "download": "Laden", "skip": "Zum Inhalt springen", "all": "← Alle Artikel",
        "by": "Von", "published": "Veröffentlicht am", "updated": "Aktualisiert am", "min": "{n} Min. Lesezeit",
        "language": "Sprache",
        "index_title": "Laterwise Blog: Lesen, Sparen und Reisen",
        "index_description": "Kurze, praktische Artikel darüber, Gespeichertes wirklich zu lesen, zum richtigen Preis zu kaufen und Reisen gut zu planen.",
        "index_h1": "Weniger speichern, mehr nutzen.",
        "index_lede": "Kurze, praktische Artikel darüber, Gespeichertes wirklich zu lesen, zum richtigen Preis zu kaufen und Reisen gut zu planen.",
        "cta_title": "Gespeichert? Laterwise bringt es zurück.",
        "cta_body": "Laterwise hebt Artikel samt deinen Markierungen offline lesbar auf, behält Preise für dich im Blick und erinnert dich vor der Abreise. Ohne Konto, kostenlos für iPhone, iPad und Mac.",
        "cta_button": "Laterwise im App Store laden",
    },
}

GERMAN_MONTHS = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
                 "September", "Oktober", "November", "Dezember"]


def esc(text):
    return html.escape(text, quote=True)


def long_date(iso, code):
    d = datetime.date.fromisoformat(iso)
    if code in ("zh-hans", "ja"):
        return f"{d.year}年{d.month}月{d.day}日"
    if code == "de":
        return f"{d.day}. {GERMAN_MONTHS[d.month - 1]} {d.year}"
    return d.strftime("%B ") + f"{d.day}, {d.year}"


def minutes(body, code):
    text = re.sub(r"<[^>]+>", " ", body)
    if code in ("zh-hans", "ja"):
        count = len(re.findall(r"[぀-ヿ㐀-鿿]", text))
        return max(1, round(count / 450))
    words = len(text.split())
    return max(1, round(words / (200 if code == "de" else 230)))


def index_path(seg):
    return BASE + seg


def post_path(seg, slug):
    return BASE + seg + slug + "/"


def store_link(campaign):
    return f"{STORE}?pt=129339260&amp;ct={campaign}&amp;mt=8"


GLOBE = ('<svg class="lang-switch-globe" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
         'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/>'
         '<line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 '
         '15.3 15.3 0 0 1 4-10z"/></svg>')
CHEVRON = ('<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" '
           'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"/></svg>')


def head(code, lang, title, description, path, alternates, extra=""):
    links = "\n".join(
        f'<link rel="alternate" hreflang="{hl}" href="{SITE}{p}">' for hl, p in alternates
    )
    links += f'\n<link rel="alternate" hreflang="x-default" href="{SITE}{alternates[0][1]}">'
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="apple-itunes-app" content="app-id=6822739724">
<link rel="canonical" href="{SITE}{path}">
{links}
<link rel="icon" type="image/png" href="/assets/laterwise/favicon.png">
<link rel="apple-touch-icon" href="/assets/laterwise/icon.png">
<link rel="stylesheet" href="/assets/style.css?v=9">
<meta property="og:site_name" content="{esc(UI[code]['brand'])}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/assets/laterwise/icon.png">
<meta property="og:locale" content="{lang.replace('-', '_')}">
<meta name="twitter:card" content="summary">
{extra}</head>"""


def header(code, here_paths, campaign):
    ui = UI[code]
    home_seg = ""
    items = []
    for c, lang, seg, label in LANGS:
        current = ' aria-current="true"' if c == code else ""
        items.append(f'          <li><a href="{here_paths[c]}" hreflang="{lang}"{current}>{label}</a></li>')
    menu = "\n".join(items)
    label = next(l for c, _, _, l in LANGS if c == code)
    return f"""<body class="laterwise">
<a class="skip-link" href="#main">{esc(ui['skip'])}</a>

<header class="site-header">
  <div class="container">
    <a class="brand" href="/laterwise/{home_seg}" style="white-space:nowrap;">
      <img class="mark" src="/assets/laterwise/icon.png" width="48" height="48" alt="">
      {esc(ui['brand'])}
    </a>
    <nav class="site-nav" aria-label="Primary">
      <span class="nav-links">
        <a href="/laterwise/#pricing">{esc(ui['pricing'])}</a>
        <a href="/laterwise/support/">{esc(ui['support'])}</a>
        <a href="/laterwise/privacy/">{esc(ui['privacy'])}</a>
        <a href="{index_path(next(s for c, _, s, _ in LANGS if c == code))}" aria-current="page">{esc(ui['blog'])}</a>
      </span>
      <details class="lang-switch">
        <summary aria-label="{esc(ui['language'])}">{GLOBE}<span class="lang-switch-label">{label}</span> {CHEVRON}</summary>
        <ul class="lang-menu">
{menu}
        </ul>
      </details>
      <a class="btn btn-primary" href="{store_link(campaign + '-header')}">{esc(ui['download'])}</a>
    </nav>
  </div>
</header>
"""


def footer(code):
    ui = UI[code]
    seg = next(s for c, _, s, _ in LANGS if c == code)
    return f"""
<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <a class="brand" href="/laterwise/">
        <img class="mark" src="/assets/laterwise/icon.png" width="28" height="28" alt="">
        {esc(ui['brand'])}
      </a>
      <nav class="footer-links" aria-label="Footer">
        <a href="{index_path(seg)}">{esc(ui['blog'])}</a>
        <a href="/laterwise/support/">{esc(ui['support'])}</a>
        <a href="/laterwise/privacy/">{esc(ui['privacy'])}</a>
        <a href="/">Velo Workspaces</a>
        <a href="mailto:laterwise@veloworkspaces.com">laterwise@veloworkspaces.com</a>
      </nav>
    </div>
    <p class="footer-fine">
      © 2026 Gaoliang Luo. Apple, the Apple logo, iPhone, iPad, Mac, Safari, iCloud, Apple Intelligence and App Store are trademarks of Apple Inc., registered in the U.S. and other countries. Laterwise is an independent app and is not affiliated with or endorsed by Apple Inc.
    </p>
  </div>
</footer>
</body>
</html>
"""


def render_post(post, code, lang, seg):
    ui = UI[code]
    copy = post[code]
    slug = post["slug"]
    path = post_path(seg, slug)
    alternates = [(l, post_path(s, slug)) for c, l, s, _ in LANGS]
    here = {c: post_path(s, slug) for c, _, s, _ in LANGS}
    campaign = f"laterwise-blog-{post['campaign']}-{code}"
    data = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": copy["title"],
        "description": copy["description"],
        "inLanguage": lang,
        "datePublished": post["published"],
        "dateModified": post["modified"],
        "author": {"@type": "Person", "name": AUTHOR},
        "publisher": {"@type": "Organization", "name": "Laterwise",
                      "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/laterwise/icon.png"}},
        "mainEntityOfPage": f"{SITE}{path}",
        "image": f"{SITE}/assets/laterwise/icon.png",
    }
    extra = (
        '<meta property="og:type" content="article">\n'
        f'<meta name="author" content="{esc(AUTHOR)}">\n'
        f'<meta property="article:author" content="{esc(AUTHOR)}">\n'
        f'<meta property="article:published_time" content="{post["published"]}">\n'
        f'<meta property="article:modified_time" content="{post["modified"]}">\n'
        f'<meta property="article:section" content="{esc(copy["eyebrow"])}">\n'
        '<script type="application/ld+json">\n'
        + json.dumps(data, ensure_ascii=False, indent=2)
        + "\n</script>\n"
    )
    updated = ""
    if post["modified"] != post["published"]:
        updated = f' · {ui["updated"]} <time datetime="{post["modified"]}">{long_date(post["modified"], code)}</time>'
    by = f'{ui["by"]} {AUTHOR}' if code in ("en", "de") else f'{ui["by"]}{AUTHOR}'
    body = copy["body"].strip("\n")
    page = head(code, lang, copy["title"], copy["description"], path, alternates, extra)
    page += "\n" + header(code, here, campaign)
    page += f"""
<main id="main">
  <article>
    <section class="section article-top">
      <div class="container article-head">
        <a class="article-back-link" href="{index_path(seg)}">{esc(ui['all'])}</a>
        <div class="article-header">
          <span class="eyebrow">{esc(copy['eyebrow'])}</span>
          <h1>{esc(copy['h1'])}</h1>
          <p class="article-lede">{esc(copy['lede'])}</p>
          <p class="article-meta">{esc(by)} · {ui['published']} <time datetime="{post['published']}">{long_date(post['published'], code)}</time>{updated}<span class="article-readtime">{esc(ui['min'].format(n=minutes(body, code)))}</span></p>
        </div>
      </div>
    </section>

    <section class="section article-main">
      <div class="container article-body">
{body}
      </div>
    </section>
  </article>

  <section class="section">
    <div class="container">
      <aside class="callout">
        <img src="/assets/laterwise/icon.png" width="56" height="56" alt="" style="border-radius:13px;">
        <div>
          <h2 style="margin-bottom:8px;">{esc(ui['cta_title'])}</h2>
          <p>{esc(ui['cta_body'])}</p>
          <p style="margin-top:14px;"><a class="btn btn-primary" href="{store_link(campaign)}">{esc(ui['cta_button'])}</a></p>
        </div>
      </aside>
    </div>
  </section>
</main>
"""
    page += footer(code)
    return path, page


def render_index(code, lang, seg):
    ui = UI[code]
    path = index_path(seg)
    alternates = [(l, index_path(s)) for c, l, s, _ in LANGS]
    here = {c: index_path(s) for c, _, s, _ in LANGS}
    data = {
        "@context": "https://schema.org",
        "@type": "Blog",
        "name": ui["index_title"],
        "description": ui["index_description"],
        "inLanguage": lang,
        "url": f"{SITE}{path}",
        "blogPost": [
            {"@type": "BlogPosting", "headline": p[code]["title"], "url": f"{SITE}{post_path(seg, p['slug'])}",
             "datePublished": p["published"], "author": {"@type": "Person", "name": AUTHOR}}
            for p in POSTS
        ],
    }
    extra = (
        '<meta property="og:type" content="website">\n'
        '<script type="application/ld+json">\n'
        + json.dumps(data, ensure_ascii=False, indent=2)
        + "\n</script>\n"
    )
    cards = "\n".join(
        f"""          <a class="blog-index-card" href="{post_path(seg, p['slug'])}">
            <div>
              <span class="eyebrow">{esc(p[code]['eyebrow'])}</span>
              <h3>{esc(p[code]['h1'])}</h3>
              <p>{esc(p[code]['description'])}</p>
            </div>
          </a>"""
        for p in POSTS
    )
    page = head(code, lang, ui["index_title"], ui["index_description"], path, alternates, extra)
    page += "\n" + header(code, here, f"laterwise-blog-index-{code}")
    page += f"""
<main id="main">
  <section class="section" style="padding-bottom:0;">
    <div class="container">
      <div class="article-header">
        <span class="eyebrow">{esc(ui['blog'])}</span>
        <h1>{esc(ui['index_h1'])}</h1>
        <p class="article-lede">{esc(ui['index_lede'])}</p>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div class="blog-index-cards">
{cards}
      </div>
    </div>
  </section>
</main>
"""
    page += footer(code)
    return path, page


def sitemap_entries():
    """Every Laterwise blog page with its hreflang alternates, for gen_sitemap.py."""
    pages = [(index_path, None, max(p["modified"] for p in POSTS), "weekly", "0.6")]
    pages += [(post_path, p["slug"], p["modified"], "monthly", "0.5") for p in POSTS]
    entries = []
    for make, slug, lastmod, freq, prio in pages:
        paths = [(l, make(s, slug) if slug else make(s)) for c, l, s, _ in LANGS]
        alt = "\n".join(f'    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{p}"/>' for l, p in paths)
        alt += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{paths[0][1]}"/>'
        for _, p in paths:
            entries.append(
                "  <url>\n"
                f"    <loc>{SITE}{p}</loc>\n"
                f"{alt}\n"
                f"    <lastmod>{lastmod}</lastmod>\n"
                f"    <changefreq>{freq}</changefreq>\n"
                f"    <priority>{prio}</priority>\n"
                "  </url>"
            )
    return entries


def write(path, page):
    target = os.path.join(REPO, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        f.write(page)


def main():
    for post in POSTS:
        for code, *_ in LANGS:
            for key in ("title", "h1", "description", "eyebrow", "lede", "body"):
                if not post[code].get(key):
                    sys.exit(f"{post['slug']}: {code} has no {key}")
    count = 0
    for code, lang, seg, _ in LANGS:
        write(*render_index(code, lang, seg))
        count += 1
        for post in POSTS:
            write(*render_post(post, code, lang, seg))
            count += 1
    print(f"wrote {count} Laterwise blog pages")


if __name__ == "__main__":
    main()
