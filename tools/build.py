#!/usr/bin/env python3
"""Build the Minimal Style Publishing blog and refresh discovery files.

The rest of the site is hand-maintained HTML. This script:

  python3 tools/build.py

reads blog/posts/*.md and writes:
  blog/index.html
  blog/<slug>/index.html
  blog/rss.xml
  sitemap.xml
  robots.txt
  llms.txt

It also adds the Blog, Advertise, and Cozy cat picks links, the RSS link, and
the current stylesheet version to the existing HTML pages, inserts the latest
posts on the home page, keeps the optional Adsly badge slot in the footer, and
adds the Google tag only when a GA4 measurement ID is set.

The Etsy shop is generated from tools/shop_data.json; see tools/shop.py.

ADDING A POST: add one Markdown file in blog/posts/ and rerun. See blog/README.md.
"""
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blog as bloglib

SITE = bloglib.SITE
SKIP_DIRS = {".git", "content", "assets"}


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path) or ROOT, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("  wrote", rel)


def html_pages():
    pages = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        rel_dir = os.path.relpath(dirpath, ROOT)
        if rel_dir == "blog" or rel_dir.startswith("blog" + os.sep):
            continue
        if rel_dir == os.path.join("books", "sewing-haven", "catalog"):
            continue
        for name in filenames:
            if name.endswith(".html") and name != "date.html" and os.path.join(rel_dir, name) != os.path.join("quilts", "index.html"):
                pages.append(os.path.join(dirpath, name))
    return pages


def ensure_blog_chrome(html, posts):
    import shop
    if shop.is_shop_page(html) and 'http-equiv="refresh"' in html:
        return html
    html = re.sub(r'/assets/style\.css\?v=\d+', "/assets/style.css?v=%s" % bloglib.CSS_V, html)
    if 'rel="alternate" type="application/rss+xml"' not in html:
        html = html.replace(
            "</head>",
            '<link rel="alternate" type="application/rss+xml" title="Minimal Style Publishing Blog" href="%s/blog/rss.xml">\n</head>' % SITE,
            1,
        )
    html = re.sub(
        r'(<nav class="nav" aria-label="Main">)(.*?)(</nav>)',
        _inject_main_nav,
        html,
        count=1,
        flags=re.S,
    )
    html = shop.add_shop_nav(html)
    html = apply_site_footer(html)
    if 'class="home-blog"' in html or "<section class=\"studio\">" in html:
        block = bloglib.home_blog_html(posts)
        if 'class="home-blog"' in html:
            html = re.sub(r'<section class="home-blog">.*?</section>\n?', block, html, count=1, flags=re.S)
        elif block and '<section class="studio">' in html:
            html = html.replace('<section class="studio">', block + '<section class="studio">', 1)
    return html


def _inject_main_nav(match):
    inner = match.group(2)
    if 'href="/blog/"' in inner:
        return match.group(0)
    if 'href="/#apps"' in inner:
        inner = inner.replace('<a href="/#apps">Apps</a>', '<a href="/#apps">Apps</a><a href="/blog/">Blog</a>', 1)
    elif 'href="/contact/"' in inner:
        inner = inner.replace('<a href="/contact/">Contact</a>', '<a href="/blog/">Blog</a><a href="/contact/">Contact</a>', 1)
    else:
        inner = '<a href="/blog/">Blog</a>' + inner
    return match.group(1) + inner + match.group(3)


def _inject_footer_nav(match):
    inner = match.group(2)
    if 'href="/blog/"' not in inner:
        if 'href="/#apps"' in inner:
            inner = inner.replace('<a href="/#apps">Apps</a>', '<a href="/#apps">Apps</a><a href="/blog/">Blog</a>', 1)
        elif 'href="/privacy/"' in inner:
            inner = '<a href="/blog/">Blog</a>' + inner
        elif 'href="/">' in inner:
            inner = inner.replace('<a href="/">Minimal Style Publishing</a>', '<a href="/">Minimal Style Publishing</a><a href="/blog/">Blog</a>', 1)
        else:
            inner = '<a href="/blog/">Blog</a>' + inner
    inner = _inject_advertise_link(inner)
    if 'href="%s"' % bloglib.COZY_PICKS_HREF not in inner:
        link = '<a href="%s">Cozy cat picks</a>' % bloglib.COZY_PICKS_HREF
        mailto = re.search(r'<a href="mailto:', inner)
        if mailto:
            inner = inner[:mailto.start()] + link + inner[mailto.start():]
        else:
            inner += link
    return match.group(1) + inner + match.group(3)


def _inject_advertise_link(inner):
    if 'href="/advertise/"' in inner:
        return inner
    contact = '<a href="/contact/">Contact</a>'
    if contact in inner:
        return inner.replace(contact, '<a href="/advertise/">Advertise</a>' + contact, 1)
    mailto = re.search(r'<a href="mailto:', inner)
    if mailto:
        return inner[:mailto.start()] + '<a href="/advertise/">Advertise</a>' + inner[mailto.start():]
    return inner + '<a href="/advertise/">Advertise</a>'


def apply_site_footer(html):
    html = re.sub(
        r'(<nav aria-label="Footer">)(.*?)(</nav>)',
        _inject_footer_nav,
        html,
        count=1,
        flags=re.S,
    )
    html = ensure_ecosystem_nav(html)
    return ensure_adsly_slot(html)


def ensure_ecosystem_nav(html):
    # Shop pages do not promote apps in their navigation or footers.
    import shop
    if shop.is_shop_page(html):
        return html
    slot = bloglib.ecosystem_nav_html()
    pattern = re.compile(
        re.escape(bloglib.ECO_START) + r".*?" + re.escape(bloglib.ECO_END),
        re.S,
    )
    if pattern.search(html):
        return pattern.sub(slot, html, count=1)
    needle = "</nav>\n<!-- adslyBadgeHtml:start -->"
    if needle in html:
        return html.replace(needle, "</nav>\n" + slot + "\n<!-- adslyBadgeHtml:start -->", 1)
    needle = "</nav>\n</div></footer>"
    if needle in html:
        return html.replace(needle, "</nav>\n" + slot + "\n</div></footer>", 1)
    return html


def ensure_adsly_slot(html):
    slot = bloglib.adsly_slot_html()
    pattern = re.compile(
        re.escape(bloglib.ADSLY_START) + r".*?" + re.escape(bloglib.ADSLY_END),
        re.S,
    )
    if pattern.search(html):
        return pattern.sub(slot, html, count=1)
    needle = "</nav>\n</div></footer>"
    if needle in html:
        return html.replace(needle, "</nav>\n" + slot + "\n</div></footer>", 1)
    return html


_GA_BLOCK = re.compile(r"\n?<!-- msp-ga:start -->.*?<!-- msp-ga:end -->", re.S)


def ensure_home_sponsor(html):
    if "data-sponsor-slot" in html:
        return html
    needle = '<section class="studio">'
    if 'class="home-blog"' in html and needle in html:
        return html.replace(needle, bloglib.sponsor_band_html() + needle, 1)
    return html


def ensure_sponsor_scripts(html):
    if "data-sponsor-slot" not in html or "/assets/sponsor-slot.js" in html:
        return html
    return html.replace("</body>", bloglib.SPONSOR_SCRIPTS + "</body>", 1)


def ensure_ga(html):
    html = _GA_BLOCK.sub("", html)
    snippet = bloglib.ga_head_html()
    if snippet:
        html = html.replace("</head>", snippet + "\n</head>", 1)
    return html


def sitemap(posts):
    urls = []
    # Keep the existing hand-maintained URLs, then add blog URLs.
    current = os.path.join(ROOT, "sitemap.xml")
    if os.path.exists(current):
        text = open(current, encoding="utf-8").read()
        urls = re.findall(r"<loc>(.*?)</loc>", text)
    for extra in ["/advertise/", "/cozy-cat-picks/", "/date", "/quilts/", "/blog/"] + [p["path"] for p in posts]:
        loc = SITE + extra
        if loc not in urls:
            urls.append(loc)
    # Drop blog URLs that no longer exist.
    keep_blog = {SITE + "/blog/"} | {p["url"] for p in posts}
    urls = [u for u in urls if "/blog/" not in u or u in keep_blog]
    body = "".join("  <url><loc>%s</loc></url>\n" % u for u in urls)
    import shop
    return shop.update_sitemap('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % body)


def main():
    import shop
    shop.build()
    posts = bloglib.load_posts(os.path.join(ROOT, "blog", "posts"))
    write("blog/index.html", bloglib.page_shell(
        "Blog | " + bloglib.NAME, bloglib.BLOG_DESC, "/blog/", bloglib.index_body(posts),
        jsonld=bloglib.index_jsonld(posts)))
    keep = set()
    for p in posts:
        keep.add(p["slug"])
        twitter = "summary_large_image" if p.get("image") else "summary"
        write("blog/%s/index.html" % p["slug"], bloglib.page_shell(
            "%s | %s" % (p["title"], bloglib.NAME), p["description"], p["path"],
            bloglib.article_body(p), extra_head=bloglib.extra_head_article(p),
            jsonld=bloglib.article_jsonld(p), og_type="article", twitter_card=twitter))
    blog_root = os.path.join(ROOT, "blog")
    for name in os.listdir(blog_root):
        path = os.path.join(blog_root, name)
        if os.path.isdir(path) and name not in keep and name != "posts":
            shutil.rmtree(path)
            print("  removed stale", "blog/" + name)
    write("blog/rss.xml", bloglib.rss(posts))
    write("llms.txt", bloglib.llms_txt(posts))
    write("robots.txt", bloglib.robots_txt())
    write("sitemap.xml", sitemap(posts))
    for path in html_pages():
        with open(path, encoding="utf-8") as fh:
            original = fh.read()
        updated = ensure_blog_chrome(original, posts)
        updated = ensure_home_sponsor(updated)
        updated = ensure_sponsor_scripts(updated)
        updated = ensure_ga(updated)
        if updated != original:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(updated)
            print("  updated", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
