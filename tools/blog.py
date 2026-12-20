#!/usr/bin/env python3
"""Blog generator for Minimal Style Publishing.

Posts live in blog/posts/*.md. Running tools/build.py writes:
  blog/index.html, blog/<slug>/index.html, blog/rss.xml,
  and (via build.py) sitemap.xml and llms.txt.

Stdlib only. Markdown support is the subset documented in blog/README.md.
"""
from __future__ import annotations

import html
import json
import os
import re
from datetime import datetime, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape as xml_esc

SITE = "https://minimalstylepublishing.com"
NAME = "Minimal Style Publishing"
EMAIL = "support@minimalstylepublishing.com"
BLOG_NAME = "Minimal Style Publishing Blog"
BLOG_DESC = (
    "Notes from Minimal Style Publishing on its iPhone games: how they play, "
    "what is live, and what is coming soon."
)

esc = html.escape


def parse_front_matter(text):
    if not text.startswith("---"):
        raise ValueError("Post must start with YAML front matter (---)")
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError("Unclosed front matter")
    meta = _parse_yaml(parts[1])
    return meta, parts[2].lstrip("\n")


def _parse_yaml(block):
    """Tiny YAML subset: scalars, quoted strings, lists of scalars, list of {q,a} maps."""
    meta = {}
    lines = block.splitlines()
    i = 0
    while i < len(lines):
        raw = lines[i]
        if not raw.strip() or raw.strip().startswith("#"):
            i += 1
            continue
        if raw.startswith(" ") or raw.startswith("\t"):
            raise ValueError("Unexpected indent in front matter: %r" % raw)
        if ":" not in raw:
            raise ValueError("Expected key: value, got %r" % raw)
        key, rest = raw.split(":", 1)
        key = key.strip()
        rest = rest.strip()
        if rest:
            meta[key] = _scalar(rest)
            i += 1
            continue
        # Nested list
        items = []
        i += 1
        while i < len(lines) and (lines[i].startswith("  ") or lines[i].startswith("\t") or not lines[i].strip()):
            line = lines[i]
            if not line.strip():
                i += 1
                continue
            stripped = line.strip()
            if stripped.startswith("- "):
                item_rest = stripped[2:].strip()
                if ":" in item_rest and not item_rest.startswith(("'", '"')):
                    obj = {}
                    k, v = item_rest.split(":", 1)
                    obj[k.strip()] = _scalar(v.strip()) if v.strip() else ""
                    i += 1
                    while i < len(lines) and lines[i].startswith("    "):
                        inner = lines[i].strip()
                        if ":" not in inner:
                            raise ValueError("Expected nested key in list item: %r" % lines[i])
                        ik, iv = inner.split(":", 1)
                        obj[ik.strip()] = _scalar(iv.strip()) if iv.strip() else ""
                        i += 1
                    items.append(obj)
                    continue
                items.append(_scalar(item_rest))
                i += 1
                continue
            raise ValueError("Expected list item, got %r" % line)
        meta[key] = items
    return meta


def _scalar(value):
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        inner = value[1:-1]
        if value[0] == '"':
            inner = inner.replace('\\"', '"').replace("\\n", "\n")
        return inner
    if value in ("true", "True"):
        return True
    if value in ("false", "False"):
        return False
    return value


def load_posts(posts_dir):
    posts = []
    if not os.path.isdir(posts_dir):
        return posts
    for name in sorted(os.listdir(posts_dir)):
        if not name.endswith(".md") or name.startswith("."):
            continue
        path = os.path.join(posts_dir, name)
        with open(path, encoding="utf-8") as fh:
            meta, body = parse_front_matter(fh.read())
        post = _normalize(meta, body, name)
        posts.append(post)
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    slugs = [p["slug"] for p in posts]
    if len(slugs) != len(set(slugs)):
        raise SystemExit("Duplicate blog slug")
    return posts


def _normalize(meta, body, filename):
    required = ("title", "description", "date", "tldr")
    for k in required:
        if not meta.get(k):
            raise SystemExit("%s is missing %r" % (filename, k))
    slug = meta.get("slug") or _slug_from_filename(filename)
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise SystemExit("Bad slug %r in %s" % (slug, filename))
    date = str(meta["date"])
    datetime.strptime(date, "%Y-%m-%d")
    updated = str(meta.get("updated") or date)
    datetime.strptime(updated, "%Y-%m-%d")
    games = meta.get("games") or []
    if isinstance(games, str):
        games = [g.strip() for g in games.split(",") if g.strip()]
    faq = meta.get("faq") or []
    for item in faq:
        if not isinstance(item, dict) or not item.get("q") or not item.get("a"):
            raise SystemExit("%s has an incomplete FAQ item" % filename)
    return {
        "file": filename,
        "title": str(meta["title"]),
        "slug": slug,
        "description": str(meta["description"]),
        "date": date,
        "updated": updated,
        "tldr": str(meta["tldr"]),
        "games": games,
        "image": str(meta.get("image") or ""),
        "image_alt": str(meta.get("image_alt") or meta["title"]),
        "faq": faq,
        "body": body,
        "path": "/blog/%s/" % slug,
        "url": SITE + "/blog/%s/" % slug,
    }


def _slug_from_filename(filename):
    stem = filename[:-3]
    m = re.match(r"\d{4}-\d{2}-\d{2}-(.+)$", stem)
    return m.group(1) if m else stem


# --- Markdown -----------------------------------------------------------------

_LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
_BOLD = re.compile(r"\*\*([^*]+)\*\*")
_ITAL = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")
_CODE = re.compile(r"`([^`]+)`")


def inline(text):
    parts = []
    pos = 0
    for m in _LINK.finditer(text):
        parts.append(_inline_plain(text[pos:m.start()]))
        href = m.group(2).strip()
        label = _inline_plain(m.group(1))
        extra = ' rel="noopener"' if href.startswith("http") else ""
        parts.append('<a href="%s"%s>%s</a>' % (esc(href, quote=True), extra, label))
        pos = m.end()
    parts.append(_inline_plain(text[pos:]))
    return "".join(parts)


def _inline_plain(text):
    text = esc(text)
    text = _CODE.sub(r"<code>\1</code>", text)
    text = _BOLD.sub(r"<strong>\1</strong>", text)
    text = _ITAL.sub(r"<em>\1</em>", text)
    return text


def markdown(src):
    lines = src.replace("\r\n", "\n").split("\n")
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("### "):
            out.append("<h3>%s</h3>" % inline(line[4:].strip()))
            i += 1
            continue
        if line.startswith("## "):
            out.append("<h2>%s</h2>" % inline(line[3:].strip()))
            i += 1
            continue
        if line.startswith("# "):
            raise SystemExit("Post body must not contain an H1; the title is the H1")
        if line.startswith("> "):
            quote = []
            while i < len(lines) and lines[i].startswith("> "):
                quote.append(lines[i][2:])
                i += 1
            out.append("<blockquote><p>%s</p></blockquote>" % inline(" ".join(quote)))
            continue
        if _is_table_row(line) and i + 1 < len(lines) and _is_table_sep(lines[i + 1]):
            table, i = _read_table(lines, i)
            out.append(table)
            continue
        if re.match(r"^[-*] ", line):
            items = []
            while i < len(lines) and re.match(r"^[-*] ", lines[i]):
                items.append("<li>%s</li>" % inline(lines[i][2:].strip()))
                i += 1
            out.append("<ul>\n%s\n</ul>" % "\n".join(items))
            continue
        if re.match(r"^\d+\. ", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\. ", lines[i]):
                items.append("<li>%s</li>" % inline(re.sub(r"^\d+\. ", "", lines[i]).strip()))
                i += 1
            out.append("<ol class=\"steps\">\n%s\n</ol>" % "\n".join(items))
            continue
        para = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not _is_block_start(lines[i]):
            para.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % inline(" ".join(para)))
    return "\n".join(out)


def _is_block_start(line):
    return (
        line.startswith("#")
        or line.startswith("> ")
        or re.match(r"^[-*] ", line)
        or re.match(r"^\d+\. ", line)
        or _is_table_row(line)
    )


def _is_table_row(line):
    s = line.strip()
    return s.startswith("|") and s.endswith("|") and s.count("|") >= 2


def _is_table_sep(line):
    s = line.strip()
    if not _is_table_row(s):
        return False
    cells = [c.strip() for c in s.strip("|").split("|")]
    return all(re.fullmatch(r":?-{3,}:?", c) for c in cells)


def _read_table(lines, i):
    header = [c.strip() for c in lines[i].strip().strip("|").split("|")]
    i += 2
    rows = []
    while i < len(lines) and _is_table_row(lines[i]):
        rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
        i += 1
    thead = "<tr>%s</tr>" % "".join("<th scope=\"col\">%s</th>" % inline(c) for c in header)
    body = []
    for row in rows:
        cells = row + [""] * (len(header) - len(row))
        tds = []
        for n, c in enumerate(cells[: len(header)]):
            tag = "th" if n == 0 else "td"
            scope = ' scope="row"' if n == 0 else ""
            tds.append("<%s%s>%s</%s>" % (tag, scope, inline(c), tag))
        body.append("<tr>%s</tr>" % "".join(tds))
    html_table = (
        '<div class="blog-table-wrap"><table class="blog-table">'
        "<thead>%s</thead><tbody>%s</tbody></table></div>"
        % (thead, "".join(body))
    )
    return html_table, i


# --- HTML pages ---------------------------------------------------------------

def rfc822(date_str):
    dt = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return format_datetime(dt)


def pretty_date(date_str):
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    return dt.strftime("%B %-d, %Y") if os.name != "nt" else dt.strftime("%B %d, %Y").replace(" 0", " ")


def json_ld(data):
    return '<script type="application/ld+json">%s</script>' % json.dumps(
        data, ensure_ascii=False, separators=(",", ":")
    )


def org_node():
    return {
        "@type": "Organization",
        "@id": SITE + "/#organization",
        "name": NAME,
        "url": SITE + "/",
        "email": EMAIL,
        "logo": SITE + "/apple-touch-icon.png",
    }


def game_node(app):
    node = {
        "@type": ["VideoGame", "SoftwareApplication"],
        "@id": SITE + "/apps/%s/#game" % app["slug"],
        "name": app["name"],
        "url": SITE + "/apps/%s/" % app["slug"],
        "applicationCategory": "GameApplication",
        "operatingSystem": "iOS",
        "publisher": {"@id": SITE + "/#organization"},
        "description": app["tagline"],
    }
    if app.get("store_url"):
        node["installUrl"] = app["store_url"]
        node["offers"] = {"@type": "Offer", "url": app["store_url"], "availability": "https://schema.org/InStock"}
    else:
        node["offers"] = {"@type": "Offer", "availability": "https://schema.org/PreOrder"}
    return node


def extra_head_blog(kind, post=None):
    bits = []
    if kind == "article" and post:
        bits.append('<meta property="article:published_time" content="%s">' % post["date"])
        bits.append('<meta property="article:modified_time" content="%s">' % post["updated"])
        bits.append('<meta property="article:author" content="%s">' % esc(NAME, quote=True))
        if post.get("image"):
            img = post["image"] if post["image"].startswith("http") else SITE + post["image"]
            bits.append('<meta property="og:image" content="%s">' % esc(img, quote=True))
            bits.append('<meta property="og:image:alt" content="%s">' % esc(post["image_alt"], quote=True))
            bits.append('<meta name="twitter:image" content="%s">' % esc(img, quote=True))
    return "\n".join(bits)


def index_body(posts):
    cards = []
    for p in posts:
        img = ""
        if p.get("image"):
            img = (
                '<a class="blog-card-shot" href="%s" tabindex="-1" aria-hidden="true">'
                '<img src="%s" alt="" width="720" height="1564" loading="lazy"></a>'
                % (p["path"], esc(p["image"], quote=True))
            )
        cards.append(
            """<li class="blog-card">
<div class="blog-card-body">
<p class="blog-card-meta"><time datetime="%s">%s</time></p>
<h2><a href="%s">%s</a></h2>
<p>%s</p>
<p class="blog-card-more"><a href="%s">Read the article<span class="arr" aria-hidden="true">&rarr;</span></a></p>
</div>
%s
</li>"""
            % (
                p["date"],
                pretty_date(p["date"]),
                p["path"],
                esc(p["title"]),
                esc(p["description"]),
                p["path"],
                img,
            )
        )
    listing = (
        '<ol class="blog-list">\n%s\n</ol>' % "\n".join(cards)
        if cards
        else "<p>The first articles are on the way.</p>"
    )
    return """<section class="intro blog-hero"><div class="in">
<p class="eyebrow">Journal</p>
<h1>Blog</h1>
<p class="lead">How our iPhone games play, what is live on the App Store, and what is coming soon. Facts on this blog come from the game pages on this site.</p>
<p class="blog-rss"><a href="/blog/rss.xml">RSS feed</a></p>
</div></section>
<section class="blog-index"><div class="in">
%s
</div></section>
""" % listing


def index_jsonld(posts):
    blog_posts = []
    for p in posts:
        blog_posts.append(
            {
                "@type": "BlogPosting",
                "headline": p["title"],
                "url": p["url"],
                "datePublished": p["date"],
                "description": p["description"],
            }
        )
    graph = [
        org_node(),
        {
            "@type": "Blog",
            "@id": SITE + "/blog/#blog",
            "name": BLOG_NAME,
            "url": SITE + "/blog/",
            "description": BLOG_DESC,
            "publisher": {"@id": SITE + "/#organization"},
            "blogPost": blog_posts,
        },
        {
            "@type": "CollectionPage",
            "@id": SITE + "/blog/#page",
            "name": BLOG_NAME,
            "url": SITE + "/blog/",
            "description": BLOG_DESC,
            "isPartOf": {"@id": SITE + "/#website"},
            "about": {"@id": SITE + "/#organization"},
            "mainEntity": {"@id": SITE + "/blog/#blog"},
        },
        {
            "@type": "WebSite",
            "@id": SITE + "/#website",
            "name": NAME,
            "url": SITE + "/",
            "publisher": {"@id": SITE + "/#organization"},
        },
    ]
    return json_ld({"@context": "https://schema.org", "@graph": graph})


def article_body(post, apps_by_slug):
    related = []
    for slug in post["games"]:
        app = apps_by_slug.get(slug)
        if not app:
            raise SystemExit("Post %s references unknown game %r" % (post["slug"], slug))
        links = ['<a href="/apps/%s/">%s</a>' % (slug, esc(app["name"]))]
        if app.get("privacy"):
            links.append('<a href="/apps/%s/privacy/">Privacy</a>' % slug)
        elif app.get("privacy_url"):
            links.append('<a href="%s">Privacy</a>' % esc(app["privacy_url"], quote=True))
        if app.get("support"):
            links.append('<a href="/apps/%s/support/">Support</a>' % slug)
        elif app.get("support_url"):
            links.append('<a href="%s">Support</a>' % esc(app["support_url"], quote=True))
        elif app.get("site"):
            links.append('<a href="%s/support/">Support</a>' % esc(app["site"].rstrip("/"), quote=True))
        related.append("<li>%s</li>" % " · ".join(links))
    related_html = ""
    if related:
        related_html = (
            '<aside class="blog-related" aria-labelledby="related-games">'
            '<h2 id="related-games">Game pages</h2><ul>%s</ul></aside>' % "".join(related)
        )
    faq_html = ""
    if post["faq"]:
        items = []
        for item in post["faq"]:
            items.append(
                "<div class=\"blog-faq-item\"><h3>%s</h3><p>%s</p></div>"
                % (esc(item["q"]), inline(item["a"]))
            )
        faq_html = (
            '<section class="blog-faq" aria-labelledby="faq-heading">'
            '<h2 id="faq-heading">FAQ</h2>%s</section>' % "".join(items)
        )
    figure = ""
    if post.get("image"):
        figure = (
            '<figure class="blog-hero-shot"><img src="%s" alt="%s" width="720" height="1564"></figure>'
            % (esc(post["image"], quote=True), esc(post["image_alt"], quote=True))
        )
    return """<article class="blog-article">
<header class="intro blog-article-hero"><div class="in blog-article-grid">
<div>
<p class="crumb"><a href="/blog/"><span aria-hidden="true">&larr;</span> Blog</a></p>
<p class="eyebrow">Minimal Style Publishing</p>
<h1>%(title)s</h1>
<p class="blog-byline">By %(name)s · <time datetime="%(date)s">%(pretty)s</time></p>
<div class="blog-tldr">
<p class="blog-tldr-k">TL;DR</p>
<p>%(tldr)s</p>
</div>
</div>
%(figure)s
</div></header>
<div class="blog-body"><div class="in">
<div class="blog-prose">
%(body)s
%(faq)s
%(related)s
<p class="blog-source">Facts in this article come from the Minimal Style Publishing game pages. Questions: <a href="mailto:%(email)s">%(email)s</a>.</p>
</div>
</div></div>
</article>
""" % {
        "title": esc(post["title"]),
        "name": NAME,
        "date": post["date"],
        "pretty": pretty_date(post["date"]),
        "tldr": inline(post["tldr"]),
        "figure": figure,
        "body": markdown(post["body"]),
        "faq": faq_html,
        "related": related_html,
        "email": EMAIL,
    }


def article_jsonld(post, apps_by_slug):
    about = []
    mentions = []
    for slug in post["games"]:
        app = apps_by_slug[slug]
        node = game_node(app)
        about.append(node)
        mentions.append({"@id": node["@id"]})
    posting = {
        "@type": "BlogPosting",
        "@id": post["url"] + "#article",
        "headline": post["title"],
        "description": post["description"],
        "datePublished": post["date"],
        "dateModified": post["updated"],
        "inLanguage": "en",
        "mainEntityOfPage": post["url"],
        "url": post["url"],
        "author": {"@id": SITE + "/#organization"},
        "publisher": {"@id": SITE + "/#organization"},
        "isPartOf": {"@id": SITE + "/blog/#blog"},
        "about": about[0] if len(about) == 1 else about,
        "mentions": mentions,
    }
    if post.get("image"):
        posting["image"] = post["image"] if post["image"].startswith("http") else SITE + post["image"]
    crumbs = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog/"},
            {"@type": "ListItem", "position": 3, "name": post["title"], "item": post["url"]},
        ],
    }
    graph = [org_node(), posting, crumbs]
    if post["faq"]:
        graph.append(
            {
                "@type": "FAQPage",
                "@id": post["url"] + "#faq",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": item["q"],
                        "acceptedAnswer": {"@type": "Answer", "text": _plain(item["a"])},
                    }
                    for item in post["faq"]
                ],
            }
        )
    return json_ld({"@context": "https://schema.org", "@graph": graph})


def _plain(text):
    text = _LINK.sub(r"\1", text)
    text = text.replace("**", "").replace("*", "").replace("`", "")
    return text


def rss(posts):
    items = []
    for p in posts:
        items.append(
            """    <item>
      <title>%(title)s</title>
      <link>%(url)s</link>
      <guid isPermaLink="true">%(url)s</guid>
      <pubDate>%(pub)s</pubDate>
      <description>%(desc)s</description>
    </item>"""
            % {
                "title": xml_esc(p["title"]),
                "url": xml_esc(p["url"]),
                "pub": rfc822(p["date"]),
                "desc": xml_esc(p["description"]),
            }
        )
    last = rfc822(posts[0]["date"]) if posts else format_datetime(datetime.now(timezone.utc))
    return """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>%(name)s</title>
    <link>%(site)s/blog/</link>
    <description>%(desc)s</description>
    <language>en</language>
    <lastBuildDate>%(last)s</lastBuildDate>
    <atom:link href="%(site)s/blog/rss.xml" rel="self" type="application/rss+xml"/>
%(items)s
  </channel>
</rss>
""" % {
        "name": xml_esc(BLOG_NAME),
        "site": SITE,
        "desc": xml_esc(BLOG_DESC),
        "last": last,
        "items": "\n".join(items),
    }


def llms_txt(apps, posts):
    lines = [
        "# %s" % NAME,
        "",
        "> %s is a small independent publisher of simple, polished mobile games and apps, made with care for iPhone. Site: %s/"
        % (NAME, SITE),
        "",
        "The studio site lists each game, its status, and links to privacy and support pages. The website itself collects nothing about visitors.",
        "",
        "## Games and apps",
        "",
    ]
    for a in apps:
        status = "Available on iPhone" if a["status"] == "live" else "Coming soon to iPhone"
        extra = ""
        if a.get("store_url"):
            extra = " App Store: %s" % a["store_url"]
        lines.append(
            "- [%s](%s/apps/%s/): %s Status: %s.%s"
            % (a["name"], SITE, a["slug"], a["tagline"], status, extra)
        )
        if a.get("privacy"):
            lines.append("  - Privacy: %s/apps/%s/privacy/" % (SITE, a["slug"]))
        elif a.get("privacy_url"):
            lines.append("  - Privacy: %s" % a["privacy_url"])
        if a.get("support"):
            lines.append("  - Support: %s/apps/%s/support/" % (SITE, a["slug"]))
        elif a.get("support_url"):
            lines.append("  - Support: %s" % a["support_url"])
        elif a.get("site"):
            lines.append("  - Support: %s/support/" % a["site"].rstrip("/"))
        if a.get("site"):
            lines.append("  - Official site: %s" % a["site"])
    lines += ["", "## Blog", "", "- [Blog index](%s/blog/)" % SITE, "- [RSS](%s/blog/rss.xml)" % SITE]
    for p in posts:
        lines.append("- [%s](%s): %s" % (p["title"], p["url"], p["description"]))
    lines += [
        "",
        "## Studio",
        "",
        "- [Home](%s/)" % SITE,
        "- [Privacy](%s/privacy/)" % SITE,
        "- [Contact](%s/contact/)" % SITE,
        "- Email: %s" % EMAIL,
        "- [Sitemap](%s/sitemap.xml)" % SITE,
        "",
    ]
    return "\n".join(lines)


def robots_txt():
    agents = [
        "*",
        "GPTBot",
        "OAI-SearchBot",
        "ChatGPT-User",
        "ClaudeBot",
        "anthropic-ai",
        "PerplexityBot",
        "Google-Extended",
        "Applebot-Extended",
    ]
    blocks = []
    for agent in agents:
        blocks.append("User-agent: %s\nAllow: /" % agent)
    return "\n\n".join(blocks) + "\n\nSitemap: %s/sitemap.xml\n" % SITE
