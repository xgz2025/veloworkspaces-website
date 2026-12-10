# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from gen_locales import ALL_LOCALES, url_for

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

PAGES = [
    ("", "weekly", "1.0"),
    ("support/", "weekly", "0.8"),
    ("privacy/", "monthly", "0.3"),
]

# When the localized pages (home, support, privacy) last changed in substance.
# Search engines use <lastmod> to decide what to recrawl, so move this only
# when their content changes.
LOCALIZED_LASTMOD = "2026-09-28"

# English-only pages with no translations yet — listed without hreflang
# alternates rather than forced through the per-locale PAGES loop, which would
# otherwise emit alternate links to /de/blog/... paths that don't exist. Blog
# posts come from blog_posts.py, with each post's dateModified as <lastmod>.
from blog_posts import POSTS

ROADMAP_LASTMOD = "2026-09-28"
# Laterwise, a second app from the same developer, has its own English-only
# marketing, support and privacy pages under /laterwise/.
# Each page's own date: the privacy page changed on Dec 10 (Crossref), and all three gained the
# Blog link that day.
LATERWISE_LASTMOD = "2026-12-10"
ENGLISH_ONLY_PAGES = [
    ("roadmap/", "weekly", "0.6", ROADMAP_LASTMOD),
    ("laterwise/", "weekly", "0.8", LATERWISE_LASTMOD),
    ("laterwise/support/", "monthly", "0.6", LATERWISE_LASTMOD),
    ("laterwise/privacy/", "monthly", "0.3", LATERWISE_LASTMOD),
    ("blog/", "weekly", "0.7", max(p["modified"] for p in POSTS)),
] + [
    (f"blog/{p['slug']}/", "monthly", "0.6", p["modified"]) for p in POSTS
]

def alternates_block(path, indent="    "):
    lines = []
    for code, seg, label in ALL_LOCALES:
        href = f"https://www.veloworkspaces.com{url_for(seg, path)}"
        lines.append(f'{indent}<xhtml:link rel="alternate" hreflang="{code}" href="{href}"/>')
    lines.append(f'{indent}<xhtml:link rel="alternate" hreflang="x-default" href="https://www.veloworkspaces.com/{path}"/>')
    return "\n".join(lines)

def build():
    entries = []
    for path, freq, prio in PAGES:
        for code, seg, label in ALL_LOCALES:
            loc = f"https://www.veloworkspaces.com{url_for(seg, path)}"
            entries.append(
                "  <url>\n"
                f"    <loc>{loc}</loc>\n"
                f"{alternates_block(path)}\n"
                f"    <lastmod>{LOCALIZED_LASTMOD}</lastmod>\n"
                f"    <changefreq>{freq}</changefreq>\n"
                f"    <priority>{prio}</priority>\n"
                "  </url>"
            )
    for path, freq, prio, lastmod in ENGLISH_ONLY_PAGES:
        loc = f"https://www.veloworkspaces.com/{path}"
        entries.append(
            "  <url>\n"
            f"    <loc>{loc}</loc>\n"
            f"    <lastmod>{lastmod}</lastmod>\n"
            f"    <changefreq>{freq}</changefreq>\n"
            f"    <priority>{prio}</priority>\n"
            "  </url>"
        )
    # The Laterwise blog, in English, Chinese, Japanese and German, with hreflang alternates.
    from render_laterwise_blog import sitemap_entries
    entries += sitemap_entries()
    body = "\n".join(entries)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        f"{body}\n"
        "</urlset>\n"
    )
    with open(os.path.join(REPO, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(xml)
    print("wrote sitemap.xml with", len(entries), "url entries")

if __name__ == "__main__":
    build()
