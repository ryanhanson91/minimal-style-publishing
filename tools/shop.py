#!/usr/bin/env python3
"""Generate the Etsy shop section from tools/shop_data.json.

Usage (from the repository root):
  python3 tools/shop.py                    # rebuild /shop/, sitemap.xml and llms.txt
  python3 tools/shop.py --upsert new.json  # add/update products, then rebuild
  python3 tools/shop.py --check            # validate data and links; write nothing

Hourly sync: run python3 tools/etsy_sync.py (see its header). Alternatively,
read every page of https://www.etsy.com/shop/MinStylePub and open
each active listing. Add one entry per Etsy listing to "products" in
tools/shop_data.json (copy the existing entry), or put new/changed entries in a
JSON list and run --upsert. Entries are matched by etsy_id; --upsert replaces
the supplied fields and keeps the rest. Then commit the data, shop/,
assets/shop/, assets/shop.css, sitemap.xml, llms.txt and any redirects.
Running python3 tools/build.py also regenerates the shop.

Required fields: etsy_id (string), slug, category, title, url, summary, images.
Optional fields: active (default true), name (short display name),
alternate_name, format, price + currency, description / included / steps
(lists of strings), facts (list of {label, value}), redirects (old paths).

Each image is {"source": "https://i.etsystatic.com/...", "alt": "..."} with an
optional "caption". The first image is the main one. Images are downloaded to
/assets/shop/<slug>/ as WebP. Pillow is needed only when downloading images.

Use only facts stated on the Etsy listing. Omit price unless it was read from
the listing. Never include personal contact details. Set "active": false when
a listing is no longer active; its page redirects to /shop/. Keep slug and
category stable; if either changes, the old URL becomes a redirect.

Categories live in the same file under "categories" ({slug, name,
description}). They only get pages and links when they contain active products.
To add a category, append an entry there. Keep the number of categories small.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import os
import re
import struct
import sys
import urllib.request
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
SITE = "https://minimalstylepublishing.com"
DATA = ROOT / "tools" / "shop_data.json"
ETSY_SHOP = "https://www.etsy.com/shop/MinStylePub"
MARK = re.compile(r'<!-- msp-shop-generated listing="([^"]*)" -->')
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def esc(value):
    return html.escape(str(value), quote=True)


def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


def save_data(data):
    write(DATA, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def write(path, text):
    path = Path(path)
    if isinstance(text, str):
        text = text.encode("utf-8")
    if path.exists() and path.read_bytes() == text:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text)


def active(data):
    return [p for p in data["products"] if p.get("active", True)]


def categories(data):
    used = {p["category"] for p in active(data)}
    return [c for c in data["categories"] if c["slug"] in used]


def product_path(p):
    return "/shop/%s/%s/" % (p["category"], p["slug"])


def category_path(c):
    return "/shop/%s/" % (c["slug"] if isinstance(c, dict) else c)


def display_name(p):
    return p.get("name") or p["title"]


def file_for(path):
    return ROOT / path.strip("/") / "index.html"


def image_paths(p, index):
    source = p["images"][index]["source"]
    digest = hashlib.sha256(source.encode("utf-8")).hexdigest()[:10]
    return "/assets/shop/%s/%02d-%s.webp" % (p["slug"], index + 1, digest)


def price_label(p):
    if p.get("price") in (None, ""):
        return ""
    value = Decimal(str(p["price"]))
    currency = p.get("currency", "USD")
    amount = "{:,.2f}".format(value)
    return "$" + amount if currency == "USD" else amount + " " + currency


def validate(data):
    cats = set()
    for c in data["categories"]:
        if not SLUG.match(c.get("slug", "")) or c["slug"] in cats:
            raise ValueError("Invalid or duplicate category: %r" % c)
        if not c.get("name") or not c.get("description"):
            raise ValueError("Category needs name and description: %r" % c)
        cats.add(c["slug"])
    ids, slugs, redirects = set(), set(), set()
    for p in data["products"]:
        for key in ("etsy_id", "slug", "category", "title", "url", "summary", "images"):
            if not p.get(key):
                raise ValueError("Product %r is missing %s" % (p.get("etsy_id"), key))
        pid = p["etsy_id"]
        if not isinstance(pid, str) or not pid.isdigit() or pid in ids:
            raise ValueError("Invalid or duplicate etsy_id: %r" % pid)
        if not SLUG.match(p["slug"]) or p["slug"] in slugs:
            raise ValueError("Invalid or duplicate product slug: %r" % p["slug"])
        ids.add(pid)
        slugs.add(p["slug"])
        if p["category"] not in cats:
            raise ValueError("Unknown category %r for %s" % (p["category"], pid))
        u = urlsplit(p["url"])
        m = re.match(r"^/listing/(\d+)(?:/.*)?$", u.path)
        if u.scheme != "https" or u.netloc not in ("www.etsy.com", "etsy.com") or not m or m.group(1) != pid:
            raise ValueError("Etsy URL does not match listing %s: %s" % (pid, p["url"]))
        for image in p["images"]:
            iu = urlsplit(image.get("source", ""))
            host = iu.hostname or ""
            if iu.scheme != "https" or not (host == "etsystatic.com" or host.endswith(".etsystatic.com")):
                raise ValueError("Image must come from the Etsy CDN: %r" % image)
            if not image.get("alt"):
                raise ValueError("Image needs alt text: %s" % pid)
        if p.get("price") not in (None, ""):
            try:
                price = Decimal(str(p["price"]))
            except InvalidOperation:
                raise ValueError("Invalid price for %s" % pid)
            if not price.is_finite() or price < 0:
                raise ValueError("Invalid price for %s" % pid)
            if not re.match(r"^[A-Z]{3}$", p.get("currency", "")):
                raise ValueError("Price for %s needs a currency such as USD" % pid)
        for key in ("description", "included", "steps"):
            if key in p and (not isinstance(p[key], list) or not all(isinstance(x, str) for x in p[key])):
                raise ValueError("%s must be a list of strings for %s" % (key, pid))
        for old in p.get("redirects", []):
            if not re.match(r"^/(?:[a-z0-9-]+/)+$", old) or old in redirects:
                raise ValueError("Invalid or duplicate redirect: %r" % old)
            protected = ("/quilts/",)
            if old == "/shop/" or old.startswith(protected):
                raise ValueError("Protected redirect path: %s" % old)
            redirects.add(old)
    generated = {"/shop/"} | {category_path(c) for c in categories(data)} | {product_path(p) for p in active(data)}
    if redirects & generated:
        raise ValueError("Redirect conflicts with a live page: %s" % sorted(redirects & generated))
    text = json.dumps(data, ensure_ascii=False).lower()
    if re.search(r"[a-z0-9._%+-]+@(?:gmail|googlemail|yahoo|hotmail|outlook|icloud)\.com", text):
        raise ValueError("Shop data contains a personal email address")


def webp_size(path):
    b = Path(path).read_bytes()[:40]
    if b[:4] != b"RIFF" or b[8:12] != b"WEBP":
        raise ValueError("Not a WebP image: %s" % path)
    kind = b[12:16]
    if kind == b"VP8X":
        return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
    if kind == b"VP8L":
        bits = int.from_bytes(b[21:25], "little")
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    if kind == b"VP8 ":
        w, h = struct.unpack("<HH", b[26:30])
        return w & 0x3FFF, h & 0x3FFF
    raise ValueError("Unsupported WebP image: %s" % path)


def download_images(data):
    from concurrent.futures import ThreadPoolExecutor

    def download(task):
        p, i, image = task
        path = image_paths(p, i)
        target = ROOT / path.lstrip("/")
        preview = target.with_suffix(".jpg")
        if target.exists() and (i != 0 or preview.exists()):
            webp_size(target)
            return
        from PIL import Image, ImageOps
        req = urllib.request.Request(image["source"], headers={"User-Agent": "Mozilla/5.0"})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=30) as response:
                    raw = response.read(25 * 1024 * 1024 + 1)
                break
            except OSError:
                if attempt == 2:
                    raise
        if len(raw) > 25 * 1024 * 1024:
            raise ValueError("Image too large: " + image["source"])
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw)))
        im.thumbnail((1200, 1200))
        if im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGBA" if "transparency" in im.info else "RGB")
        out = io.BytesIO()
        im.save(out, "WEBP", quality=80, method=4)
        write(target, out.getvalue())
        if i == 0:
            bg = Image.new("RGB", im.size, "white")
            if im.mode == "RGBA":
                bg.paste(im, mask=im.getchannel("A"))
            else:
                bg.paste(im)
            bg.thumbnail((1000, 1000))
            out = io.BytesIO()
            bg.save(out, "JPEG", quality=78, optimize=True)
            write(preview, out.getvalue())

    tasks = [(p, i, image) for p in active(data) for i, image in enumerate(p["images"])]
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(download, tasks))


def img(p, i=0, priority=False):
    path = image_paths(p, i)
    w, h = webp_size(ROOT / path.lstrip("/"))
    loading = 'fetchpriority="high"' if priority else 'loading="lazy" decoding="async"'
    return '<img src="%s" width="%d" height="%d" alt="%s" %s>' % (
        esc(path), w, h, esc(p["images"][i]["alt"]), loading)


def preview_path(p):
    return str(Path(image_paths(p, 0)).with_suffix(".jpg"))


def ld(data):
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    text = text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return "" .join(['<script type="application/ld+json">', text, '</', 'script>'])


def page(title, desc, path, body, structured, image=None, listing=""):
    import blog
    current = ' aria-current="page"' if path == "/shop/" else ""
    social = '<meta property="og:image" content="%s">' % esc(SITE + image) if image else ""
    return """<!doctype html>
<!-- msp-shop-generated listing="%(listing)s" -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%(title)s | Minimal Style Publishing</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Minimal Style Publishing">
<meta property="og:title" content="%(title)s | Minimal Style Publishing">
<meta property="og:description" content="%(desc)s">
<meta property="og:url" content="%(url)s">
%(social)s
<meta name="twitter:card" content="%(card)s">
<meta name="theme-color" content="#f6f1e8">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/newsreader.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css?v=%(css)s">
<link rel="stylesheet" href="/assets/shop.css?v=1">
<link rel="alternate" type="application/rss+xml" title="Minimal Style Publishing Blog" href="%(site)s/blog/rss.xml">
%(ld)s%(ga)s
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="head"><div class="wrap head-in">
<a class="brand" href="/" aria-label="Minimal Style Publishing, home"><img src="/favicon.svg" alt="" width="36" height="36"><span><b>Minimal</b> Style Publishing</span></a>
<nav class="nav" aria-label="Main"><a href="/blog/">Blog</a><a href="/tools/">Tools</a><a href="/books/">Books</a><a href="/shop/"%(current)s>Shop</a><a href="/privacy/">Privacy</a><a href="/contact/">Contact</a></nav>
</div></header>
<main id="main">
%(body)s
</main>
<footer class="foot"><div class="wrap foot-in">
<div class="foot-brand"><img src="/favicon.svg" alt="" width="32" height="32"><div><p class="foot-name">Minimal Style Publishing</p><p class="foot-copy">&copy; 2026 Minimal Style Publishing. All rights reserved.</p></div></div>
<nav aria-label="Footer"><a href="/blog/">Blog</a><a href="/tools/">Tools</a><a href="/books/">Books</a><a href="/shop/">Shop</a><a href="/privacy/">Privacy</a><a href="/advertise/">Advertise</a><a href="/contact/">Contact</a><a href="/copyright/">Copyright</a><a href="/cozy-cat-picks/">Cozy cat picks</a></nav>
<!-- adslyBadgeHtml:start --><!-- adslyBadgeHtml:end -->
</div></footer>
</body>
</html>
""" % dict(listing=esc(listing), title=esc(title), desc=esc(desc), url=esc(SITE + path),
           social=social, card="summary_large_image" if image else "summary",
           css=blog.CSS_V, site=SITE, ld=ld(structured), ga=blog.ga_head_html(),
           current=current, body=body)


def buy(p, secondary=False, aria=False):
    label = ' aria-label="Buy %s on Etsy"' % esc(display_name(p)) if aria else ""
    return '<a class="btn%s" href="%s"%s>Buy on Etsy</a>' % (" ghost" if secondary else "", esc(p["url"]), label)


def card(p, data):
    c = next(c for c in data["categories"] if c["slug"] == p["category"])
    price = price_label(p)
    details = " &middot; ".join(esc(x) for x in (price, p.get("format", "")) if x)
    return """<article class="shop-card">
<a class="shop-card-image" href="%(path)s" tabindex="-1" aria-hidden="true">%(img)s</a>
<div class="shop-card-body"><p class="eyebrow">%(cat)s</p>
<h3><a href="%(path)s">%(name)s</a></h3>
<p>%(summary)s</p>
<p class="shop-card-price">%(details)s</p>
<div class="row"><a class="btn ghost" href="%(path)s" aria-label="View %(name)s">View details</a>%(buy)s</div>
</div></article>""" % dict(path=product_path(p), img=img(p), cat=esc(c["name"]),
                           name=esc(display_name(p)), summary=esc(p["summary"]),
                           details=details, buy=buy(p, aria=True))


def grid(products, data):
    return '<div class="shop-grid">\n%s\n</div>' % "\n".join(card(p, data) for p in products)


def breadcrumbs(items):
    visible = []
    for i, (name, path) in enumerate(items):
        if i == len(items) - 1:
            visible.append('<span aria-current="page">%s</span>' % esc(name))
        else:
            visible.append('<a href="%s">%s</a>' % (esc(path), esc(name)))
    node = {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": name, "item": SITE + path}
                                for i, (name, path) in enumerate(items)]}
    return '<nav class="shop-crumbs" aria-label="Breadcrumb">%s</nav>' % ' <span aria-hidden="true">/</span> '.join(visible), ld(node)


def count_label(n):
    return "%d product%s" % (n, "" if n == 1 else "s")


def collection(name, desc, path, products):
    return {"@context": "https://schema.org", "@type": "CollectionPage", "name": name,
            "description": desc, "url": SITE + path,
            "mainEntity": {"@type": "ItemList", "numberOfItems": len(products),
                           "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                                "name": display_name(p), "url": SITE + product_path(p)}
                                               for i, p in enumerate(products)]}}


def hub(data):
    products = active(data)
    cats = []
    for c in categories(data):
        n = sum(1 for p in products if p["category"] == c["slug"])
        cats.append('<a class="shop-category" href="%s"><span class="shop-category-name">%s</span><span>%s</span><small>%s &rarr;</small></a>' % (
            category_path(c), esc(c["name"]), esc(c["description"]), count_label(n)))
    desc = "Printable and digital goods from Minimal Style Publishing. Browse the shop and buy on Etsy."
    body = """<section class="shop-intro"><div class="wrap">
<p class="eyebrow">Printable &amp; digital goods</p>
<h1>Shop</h1>
<p class="lead">Printable and digital goods from Minimal Style Publishing. Every purchase is made in our MinStylePub shop on Etsy.</p>
</div></section>
<section class="shop-band"><div class="wrap">
<h2>Browse by category</h2>
<div class="shop-categories">%s</div>
</div></section>
<section class="shop-band alt" id="all-products"><div class="wrap">
<div class="shop-heading"><h2>All products</h2><span class="shop-note">%s</span></div>
%s
<p class="shop-visit"><a class="btn ghost" href="%s">Visit MinStylePub on Etsy</a></p>
</div></section>""" % ("\n".join(cats), count_label(len(products)), grid(products, data), ETSY_SHOP)
    return page("Shop", desc, "/shop/", body, collection("Shop", desc, "/shop/", products),
                preview_path(products[0]) if products else None)


def category_page(c, data):
    products = [p for p in active(data) if p["category"] == c["slug"]]
    path = category_path(c)
    crumbs, crumb_ld = breadcrumbs([("Shop", "/shop/"), (c["name"], path)])
    body = """<section class="shop-intro"><div class="wrap">
%s
<h1>%s</h1>
<p class="lead">%s</p>
</div></section>
<section class="shop-band"><div class="wrap">
<div class="shop-heading"><h2>All %s</h2><span class="shop-note">%s</span></div>
%s
</div></section>""" % (crumbs, esc(c["name"]), esc(c["description"]),
                        esc(c["name"].lower()), count_label(len(products)), grid(products, data))
    return page(c["name"], c["description"], path, body + "\n" + crumb_ld,
                collection(c["name"], c["description"], path, products), preview_path(products[0]))


def product_page(p, data):
    c = next(c for c in data["categories"] if c["slug"] == p["category"])
    path = product_path(p)
    name = display_name(p)
    crumbs, crumb_ld = breadcrumbs([("Shop", "/shop/"), (c["name"], category_path(c)), (name, path)])
    offer = {"@type": "Offer", "url": p["url"]}
    if p.get("price") not in (None, ""):
        offer.update(price=str(p["price"]), priceCurrency=p["currency"])
    node = {"@context": "https://schema.org", "@type": "Product", "name": p["title"],
            "sku": p["etsy_id"], "description": p["summary"],
            "image": [SITE + image_paths(p, i) for i in range(len(p["images"]))],
            "url": SITE + path, "category": c["name"],
            "brand": {"@type": "Brand", "name": "Minimal Style Publishing"}, "offers": offer}
    if p.get("alternate_name"):
        node["alternateName"] = p["alternate_name"]

    def price_html():
        price = price_label(p)
        if price:
            return '<p class="shop-price">%s <span>%s</span></p>' % (
                esc(price), esc((p.get("format") + " on Etsy") if p.get("format") else "Price on Etsy"))
        if p.get("format"):
            return '<p class="shop-note">%s</p>' % esc(p["format"])
        return ""

    first = p["images"][0]
    caption = "<figcaption>%s</figcaption>" % esc(first["caption"]) if first.get("caption") else ""
    parts = ["""<section class="shop-product"><div class="wrap">
%s
<div class="shop-product-grid">
<div>
<p class="eyebrow">%s</p>
<h1>%s</h1>
<p class="lead">%s</p>
%s
<p class="row">%s<a class="btn ghost" href="#details">Product details</a></p>
<p class="shop-note">Buying happens on Etsy, in the MinStylePub shop.</p>
</div>
<figure class="shop-figure">%s%s</figure>
</div>
</div></section>""" % (crumbs, esc(c["name"] + (" · " + p["alternate_name"] if p.get("alternate_name") else "")),
                         esc(name), esc(p["summary"]), price_html(), buy(p), img(p, 0, True), caption)]
    if len(p["images"]) > 1:
        figures = []
        for i in range(1, len(p["images"])):
            cap = p["images"][i].get("caption")
            figures.append('<figure class="shop-figure"><a href="%s">%s</a>%s</figure>' % (
                image_paths(p, i), img(p, i), "<figcaption>%s</figcaption>" % esc(cap) if cap else ""))
        parts.append('<section class="shop-band"><div class="wrap"><h2>More images</h2><div class="shop-gallery">%s</div></div></section>' % "".join(figures))

    details = "".join("<p>%s</p>" % esc(x) for x in p.get("description", [p["summary"]]))
    parts.append('<section class="shop-band alt" id="details"><div class="wrap shop-copy"><h2>About this product</h2>%s</div></section>' % details)
    columns = []
    if p.get("included"):
        columns.append("<div><h2>What's included</h2><ul>%s</ul></div>" % "".join("<li>%s</li>" % esc(x) for x in p["included"]))
    if p.get("steps"):
        columns.append("<div><h2>Getting started</h2><ol>%s</ol></div>" % "".join("<li>%s</li>" % esc(x) for x in p["steps"]))
    if columns:
        parts.append('<section class="shop-band"><div class="wrap shop-two">%s</div></section>' % "".join(columns))
    if p.get("facts"):
        facts = "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (esc(f["label"]), esc(f["value"])) for f in p["facts"])
        parts.append('<section class="shop-band alt"><div class="wrap"><h2>Before you buy</h2><dl class="shop-facts">%s</dl></div></section>' % facts)

    others = [q for q in active(data) if q["category"] == p["category"] and q["etsy_id"] != p["etsy_id"]]
    others += [q for q in active(data) if q["category"] != p["category"]]
    if others:
        parts.append('<section class="shop-band"><div class="wrap"><h2>More from the shop</h2>%s</div></section>' % grid(others[:3], data))
    parts.append("""<section class="shop-band shop-final"><div class="wrap">
<h2>%s</h2>
%s
<p class="row">%s</p>
<p class="shop-note">See the Etsy listing for the current price and availability.</p>
</div></section>""" % (esc(name), price_html(), buy(p)))
    parts.append(crumb_ld)
    return page(name, p["summary"], path, "\n".join(parts), node, preview_path(p), p["etsy_id"])


def redirect_page(target, listing=""):
    return """<!doctype html>
<!-- msp-shop-generated listing="%s" -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>This page has moved | Minimal Style Publishing</title>
<link rel="canonical" href="%s%s">
<meta http-equiv="refresh" content="0; url=%s">
</head>
<body>
<main><p>This page has moved. <a href="%s">Continue to the Shop</a>.</p></main>
</body>
</html>
""" % (esc(listing), SITE, esc(target), esc(target), esc(target))


def md(text):
    return str(text).replace("[", "\\[").replace("]", "\\]").replace("\n", " ")


def llms_lines(data=None):
    data = data or load()
    lines = ["## Shop", "",
             "- [Shop](%s/shop/): printable and digital goods sold in the MinStylePub shop on Etsy: %s" % (SITE, ETSY_SHOP)]
    for c in categories(data):
        lines.append("- [%s](%s%s): %s" % (md(c["name"]), SITE, category_path(c), md(c["description"])))
        for p in active(data):
            if p["category"] == c["slug"]:
                price = price_label(p)
                lines.append("  - [%s](%s%s): %s%s Buy on Etsy: %s" % (
                    md(display_name(p)), SITE, product_path(p), md(p["summary"]),
                    (" Price: %s." % price) if price else "", p["url"]))
    return lines + [""]


def page_paths(data):
    return ["/shop/"] + [category_path(c) for c in categories(data)] + [product_path(p) for p in active(data)]


def read(path):
    return Path(path).read_text(encoding="utf-8")


def update_sitemap(text, data=None):
    data = data or load()
    removed = {SITE + old for p in data["products"] for old in p.get("redirects", [])}
    desired = [SITE + p for p in page_paths(data)]
    existing = re.findall(r"<loc>(.*?)</loc>", text)
    for loc in existing:
        if loc in removed or (loc.startswith(SITE + "/shop/") and loc not in desired):
            text = re.sub(r"[ \t]*<url>\s*<loc>%s</loc>.*?</url>\n?" % re.escape(loc), "", text, flags=re.S)
    present = set(re.findall(r"<loc>(.*?)</loc>", text))
    add = "".join("  <url><loc>%s</loc></url>\n" % loc for loc in desired if loc not in present)
    return text.replace("</urlset>", add + "</urlset>")


def update_llms(text, data=None):
    block = "\n".join(llms_lines(data)) + "\n"
    pattern = re.compile(r"^## (?:Shop|Planners)\n.*?(?=^## |\Z)", re.M | re.S)
    if pattern.search(text):
        return pattern.sub(lambda _: block, text, count=1)
    marker = "## Blog\n"
    if marker in text:
        return text.replace(marker, block + marker, 1)
    return text.rstrip() + "\n\n" + block


BOOKS_LINK = re.compile(r'<a\b[^>]*\bhref="/books/"[^>]*>Books</a>')


def add_shop_nav(text):
    def add(m):
        nav = m.group(0)
        if 'href="/shop/"' in nav:
            return nav
        return BOOKS_LINK.sub(lambda b: b.group(0) + '<a href="/shop/">Shop</a>', nav, count=1)
    return re.sub(r'<nav\b[^>]*aria-label="(?:Main|Footer)"[^>]*>.*?</nav>', add, text, flags=re.S)


HOME = re.compile(r'<section class="(?:planner-band shop-home|shop-band shop-home|planner-band)" id="(?:planners|shop)"[^>]*>.*?</section>', re.S)


def update_home(text, data=None):
    data = data or load()
    products = active(data)
    if not products or not HOME.search(text):
        return text
    p = products[0]
    block = """<section class="shop-band shop-home" id="shop"><span id="planners" class="shop-anchor" aria-hidden="true"></span><div class="wrap">
<div class="shop-home-card">
<div>
<p class="eyebrow">Shop</p>
<h2>Printable &amp; digital goods</h2>
<p>Browse our printable and digital goods, available to buy in the MinStylePub shop on Etsy.</p>
<p class="row"><a class="btn" href="/shop/">Visit the Shop</a></p>
</div>
<a href="/shop/" tabindex="-1" aria-hidden="true">%s</a>
</div>
</div>
</section>""" % img(p).replace('alt="%s"' % esc(p["images"][0]["alt"]), 'alt=""')
    text = HOME.sub(lambda _: block, text, count=1)
    link = '<link rel="stylesheet" href="/assets/shop.css?v=1">'
    if "/assets/shop.css" not in text:
        if '<link rel="stylesheet" href="/assets/planners.css?v=1">' in text:
            text = text.replace('<link rel="stylesheet" href="/assets/planners.css?v=1">', link)
        else:
            text = text.replace("</head>", link + "\n</head>", 1)
    return text


def is_shop_page(text):
    return bool(MARK.search(text))


def generated_files(data):
    found = {}
    shop = ROOT / "shop"
    candidates = list(shop.rglob("index.html")) if shop.exists() else []
    candidates += [file_for(old) for p in data["products"] for old in p.get("redirects", [])]
    # Redirects outside /shop are also discovered through their own marker.
    for path in candidates:
        if path.exists():
            m = MARK.search(read(path)[:300])
            if m:
                found["/" + path.parent.relative_to(ROOT).as_posix() + "/"] = (path, html.unescape(m.group(1)))
    return found


def upsert(data, entries):
    if isinstance(entries, dict):
        entries = [entries]
    if not isinstance(entries, list):
        raise ValueError("Upsert file must contain a product object or a list of products")
    by_id = {p["etsy_id"]: p for p in data["products"]}
    for entry in entries:
        pid = str(entry.get("etsy_id", ""))
        entry = dict(entry, etsy_id=pid)
        if pid in by_id:
            by_id[pid].update(entry)
        else:
            data["products"].append(entry)
            by_id[pid] = entry
    validate(data)
    return data


def build(data=None):
    data = data or load()
    validate(data)
    download_images(data)
    outputs = {"/shop/": hub(data)}
    for c in categories(data):
        outputs[category_path(c)] = category_page(c, data)
    products = active(data)
    by_id = {p["etsy_id"]: p for p in products}
    for p in products:
        outputs[product_path(p)] = product_page(p, data)
    previous = generated_files(data)
    redirects = {}
    for p in data["products"]:
        target = product_path(p) if p.get("active", True) else "/shop/"
        for old in p.get("redirects", []):
            redirects[old] = (target, p["etsy_id"])
    for old, (_, pid) in previous.items():
        if old not in outputs and old not in redirects:
            target = product_path(by_id[pid]) if pid in by_id else "/shop/"
            redirects[old] = (target, pid)
    for old, (target, pid) in redirects.items():
        outputs[old] = redirect_page(target, pid)
    for path in outputs:
        target = file_for(path)
        if target.exists() and not is_shop_page(read(target)):
            # Only the original planner page may be replaced on first migration.
            if path != "/planners/paycheck-budget-planner/":
                raise ValueError("Refusing to overwrite a page not generated by tools/shop.py: " + str(target))
    write(ROOT / "assets" / "shop.css", CSS)
    for path, text in outputs.items():
        write(file_for(path), text)
    write(ROOT / "sitemap.xml", update_sitemap(read(ROOT / "sitemap.xml"), data))
    write(ROOT / "llms.txt", update_llms(read(ROOT / "llms.txt"), data))
    home = ROOT / "index.html"
    write(home, update_home(read(home), data))
    files = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if not d.startswith(".") and d not in ("assets", "content", "quilts")]
        rel = Path(dirpath).relative_to(ROOT).as_posix()
        if rel == "books/sewing-haven/catalog" or rel.startswith("books/sewing-haven/catalog/"):
            continue
        for name in filenames:
            if name.endswith(".html") and not (rel == "." and name == "date.html"):
                files.append(Path(dirpath) / name)
    for path in files:
        original = read(path)
        updated = add_shop_nav(original)
        if updated != original:
            write(path, updated)
    print("Shop generated: %d products, %d categories, %d redirects." % (len(products), len(categories(data)), len(redirects)))


def check():
    from html.parser import HTMLParser

    class Links(HTMLParser):
        def __init__(self):
            super().__init__()
            self.links, self.ids = [], set()

        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if a.get("id"):
                self.ids.add(a["id"])
            for key in ("href", "src"):
                if a.get(key):
                    self.links.append(a[key])
            if tag == "meta" and a.get("http-equiv", "").lower() == "refresh":
                m = re.search(r"url=(.+)", a.get("content", ""), re.I)
                if m:
                    self.links.append(m.group(1))

    def parse(path):
        parser = Links()
        parser.feed(read(path))
        return parser

    data = load()
    validate(data)
    paths = set(page_paths(data)) | set(generated_files(data))
    errors, checked = [], 0
    sources = [file_for(p) for p in sorted(paths)]
    for source in sources + [ROOT / "index.html"]:
        if not source.exists():
            errors.append("Missing page: %s" % source)
            continue
        rel = source.relative_to(ROOT).as_posix()
        base = "/" if rel == "index.html" else "/" + str(Path(rel).parent.as_posix()) + "/"
        from urllib.parse import urljoin
        for link in parse(source).links:
            u = urlsplit(urljoin(SITE + base, link))
            if u.scheme not in ("http", "https"):
                continue
            if source != ROOT / "index.html" and (
                u.path.startswith("/apps/") or u.netloc in ("apps.apple.com", "clappycat.com", "tallyforcalies.com", "webgames.minimalstylepublishing.com")
            ):
                errors.append("%s links to an app: %s" % (rel, link))
            if u.netloc != urlsplit(SITE).netloc:
                continue
            target = ROOT / unquote(u.path).lstrip("/")
            if target.is_dir():
                target = target / "index.html"
            checked += 1
            if not target.is_file():
                errors.append("%s: broken link %s" % (rel, link))
            elif u.fragment and target.suffix == ".html" and unquote(u.fragment) not in parse(target).ids:
                errors.append("%s: missing anchor %s" % (rel, link))
    sitemap = read(ROOT / "sitemap.xml")
    llms = read(ROOT / "llms.txt")
    for path in page_paths(data):
        if "<loc>%s%s</loc>" % (SITE, path) not in sitemap:
            errors.append("Missing from sitemap: " + path)
        if SITE + path not in llms:
            errors.append("Missing from llms.txt: " + path)
    for path in sources:
        if path.exists():
            for block in re.findall(r'<script type="application/ld\+json">(.*?)<\/script>', read(path), re.S):
                json.loads(block)
    if errors:
        raise SystemExit("\n".join(errors))
    print("Shop check passed: %d pages, %d internal links and assets." % (len(sources), checked))


CSS = """/* Etsy shop. Generated by tools/shop.py; uses the studio tokens in style.css. */
.shop-intro{padding:clamp(36px,6vw,80px) 0 clamp(24px,4vw,44px)}
.shop-intro h1,.shop-product h1{font-size:clamp(2.2rem,5vw,3.8rem);margin:0 0 16px;overflow-wrap:break-word}
.shop-intro .lead{max-width:44rem}
.shop-band{padding:clamp(36px,5vw,64px) 0}
.shop-band.alt{background:var(--paper-2);border-block:1px solid var(--line)}
.shop-band h2{margin-bottom:16px}
.shop-categories,.shop-grid,.shop-gallery{display:grid;gap:20px}
.shop-categories{grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr))}
.shop-grid{grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr))}
.shop-gallery{grid-template-columns:repeat(auto-fill,minmax(min(100%,280px),1fr))}
.shop-category{display:flex;flex-direction:column;gap:8px;padding:22px;background:var(--card);border:1px solid var(--line);border-radius:16px;color:var(--muted);text-decoration:none}
.shop-category-name{font-family:var(--serif);font-size:1.65rem;color:var(--ink);line-height:1.15}
.shop-category small{font-size:.95rem;color:var(--ink);font-weight:600}
.shop-card{display:flex;flex-direction:column;min-width:0;background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden}
.shop-card-image img{display:block;width:100%;height:auto;aspect-ratio:5/4;object-fit:contain;background:var(--paper-2)}
.shop-card-body{display:flex;flex:1;flex-direction:column;padding:20px}
.shop-card-body h3{font-size:1.55rem;margin:0 0 10px;overflow-wrap:anywhere}
.shop-card-body h3 a{color:var(--ink);text-decoration:none}
.shop-card-body h3 a:hover,.shop-category:hover .shop-category-name{text-decoration:underline}
.shop-card-body>p{color:var(--muted)}
.shop-card-body .shop-card-price{margin-top:auto;padding-top:12px;color:var(--ink);font-weight:650}
.shop-heading{display:flex;align-items:baseline;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-bottom:20px}
.shop-heading h2{margin:0}
.shop-note{color:var(--muted);font-size:.95rem}
.shop-visit{margin-top:28px}
.shop-product{padding:28px 0 clamp(36px,5vw,64px)}
.shop-crumbs{font-size:.92rem;color:var(--muted);margin:0 0 28px;display:flex;gap:6px;flex-wrap:wrap}
.shop-crumbs a{color:var(--ink)}
.shop-product-grid,.shop-two,.shop-home-card{display:grid;gap:32px;align-items:center}
.shop-product-grid>*{min-width:0}
.shop-figure{margin:0;min-width:0}
.shop-figure img,.shop-home-card img{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:16px;background:var(--card);box-shadow:var(--shadow)}
.shop-figure figcaption{color:var(--muted);font-size:.85rem;margin-top:10px}
.shop-price{font-family:var(--serif);font-size:clamp(2rem,4vw,2.8rem);color:var(--ink);margin:20px 0 16px;line-height:1}
.shop-price span{font:400 .95rem/1.4 var(--sans);color:var(--muted);margin-left:8px}
.shop-copy{margin-inline:0}.shop-copy>*{max-width:800px}
.shop-copy p{font-size:1.08rem}
.shop-two{align-items:start}
.shop-two li{margin-bottom:10px}
.shop-facts{display:grid;margin:22px 0 0;max-width:900px}
.shop-facts div{display:grid;gap:4px;padding:16px 0;border-bottom:1px solid var(--line)}
.shop-facts dt{font-weight:650;color:var(--ink)}
.shop-facts dd{margin:0;color:var(--muted)}
.shop-final{border-top:1px solid var(--line)}
.shop-final h2{margin-bottom:0}
.shop-home{position:relative}
.shop-anchor{position:absolute;top:0}
.shop-home-card{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:clamp(20px,4vw,36px)}
.shop-home-card>*{min-width:0}
@media(min-width:700px){.shop-facts div{grid-template-columns:220px minmax(0,1fr);gap:24px}}
@media(min-width:760px){.shop-two{grid-template-columns:repeat(2,minmax(0,1fr));gap:56px}.shop-home-card{grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:40px}}
@media(min-width:900px){.shop-product-grid{grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);gap:48px}}
@media(min-width:760px){
.shop-categories:has(>.shop-category:only-child){grid-template-columns:minmax(0,1fr)}
.shop-grid:has(>.shop-card:only-child){grid-template-columns:minmax(0,1fr)}
.shop-grid>.shop-card:only-child{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
.shop-grid>.shop-card:only-child .shop-card-body{padding:32px;justify-content:center}
}
@media(max-width:560px){.shop-price span{display:block;margin:8px 0 0}}
"""


def main():
    parser = argparse.ArgumentParser(description="Generate the Etsy shop from tools/shop_data.json.")
    parser.add_argument("--upsert", metavar="FILE", help="JSON product or list of products to add or update by etsy_id")
    parser.add_argument("--check", action="store_true", help="validate data, generated pages and local links without writing")
    args = parser.parse_args()
    if args.check:
        check()
        return
    data = load()
    if args.upsert:
        previous = load()
        data = upsert(data, json.loads(Path(args.upsert).read_text(encoding="utf-8")))
        # Remember old URLs if a product changes its slug or category.
        before = {p["etsy_id"]: p for p in previous["products"]}
        for p in data["products"]:
            old = before.get(p["etsy_id"])
            if old and product_path(old) != product_path(p):
                p.setdefault("redirects", [])
                if product_path(old) not in p["redirects"]:
                    p["redirects"].append(product_path(old))
            if p.get("redirects") and product_path(p) in p["redirects"] and p.get("active", True):
                p["redirects"].remove(product_path(p))
        validate(data)
        download_images(data)
        save_data(data)
    build(data)


if __name__ == "__main__":
    main()
