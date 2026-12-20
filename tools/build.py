#!/usr/bin/env python3
"""Builds the Minimal Style Publishing website (plain static HTML).

  python3 tools/build.py                      write pages into the repo root
  python3 tools/build.py --out DIR [--demo]   write a preview copy elsewhere (--demo adds a fake app)

BLOG: add a Markdown file in blog/posts/ and rerun. See blog/README.md.

ADDING AN APP: append one dict to APPS and rerun. Fields:
  slug, name, tagline, status ("coming-soon" or "live"), platform
  store_url  real store link; required when status is "live"; never guess one
  site       the app's own website, if it has one (optional)
  privacy, terms, support   HTML text for that page. A sub-page at /apps/<slug>/<page>/
                            is built only when its text is supplied here.
No text is ever generated for you, so no legal page can appear without real wording.
"""
import argparse, html, os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blog as bloglib

SITE = "https://minimalstylepublishing.com"
NAME = "Minimal Style Publishing"
EMAIL = "support@minimalstylepublishing.com"
YEAR = 2026
UPDATED = "December 15, 2026"
CSS_V = "7"
ADS = "google.com, pub-6975433244908534, DIRECT, f08c47fec0942fa0\n"

# Real app icons (256px copies of each game's own App Store icon) and one real screenshot per game, for the home page.
SHOWCASE = {
    "clappy-cat": ("/assets/apps/clappy-cat/01-garden.webp", "Clappy Cat gameplay in the garden: the tabby cat clapping a fly", 720, 1564),
    "winnow": ("/assets/apps/winnow/01-start.webp", "Winnow at the start of a round, with four rule cards", 780, 1688),
    "lamplight-mine": ("/assets/apps/lamplight-mine/01-mine.webp", "Lamplight Mine: the miner digging underground with a lamp", 720, 1558),
    "phi-bloom": ("/assets/apps/phi-bloom/03-bloom.webp", "A level 5 bloom in Phi Bloom, with Fibonacci spirals", 720, 1564),
    "nap-spots": ("/assets/apps/nap-spots/01-home.webp", "The Nap Spots home screen, with a cat asleep on a pink cushion", 720, 1564),
}
HERO_SHOTS = ["clappy-cat", "phi-bloom", "nap-spots"]

APPLE_SVG = ('<svg class="ico-apple" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false">'
             '<path fill="currentColor" d="M16.37 12.78c-.02-2.3 1.88-3.4 1.96-3.46-1.07-1.56-2.73-1.78-3.32-1.8-1.41-.14-2.76.83-3.47.83-.72 0-1.82-.81-3-.79-1.54.02-2.96.9-3.75 2.27-1.6 2.78-.41 6.89 1.15 9.15.76 1.1 1.67 2.34 2.86 2.3 1.15-.05 1.58-.74 2.97-.74 1.38 0 1.78.74 3 .72 1.24-.02 2.02-1.12 2.78-2.23.87-1.28 1.23-2.52 1.25-2.58-.03-.01-2.4-.92-2.43-3.67zM14.1 5.98c.63-.77 1.06-1.83.94-2.9-.91.04-2.02.61-2.67 1.37-.59.68-1.1 1.76-.96 2.8 1.02.08 2.05-.52 2.69-1.27z"/></svg>')


def T(name):
    """Long page text lives in content/<app>/<file>.html so this list stays readable."""
    with open(os.path.join(ROOT, "content", name), encoding="utf-8") as fh:
        return fh.read()


APPS = [
    {
        "slug": "clappy-cat",
        "name": "Clappy Cat",
        "tagline": "Tap to jump. Clap the bug. A one-tap timing game with 154 levels, 26 cats and one cat who just wants two hours of sleep.",
        "status": "live",
        "platform": "iPhone",
        "store_url": "https://apps.apple.com/us/app/clappy-cat/id6788900569",
        "site": "https://clappycat.com",
        "privacy_url": "https://clappycat.com/privacy/",
        "support_url": "https://clappycat.com/support/",
        # Extra content for this app's own page. Images in assets/apps/clappy-cat/ are real game screenshots.
        "sections": """<section class="app-shots" aria-label="Screenshots"><div class="in shots">
<figure><img src="/assets/apps/clappy-cat/02-pirate-ship.webp" alt="Clappy Cat gameplay on the pirate ship with Captain Cat" width="720" height="1564"></figure>
<figure><img src="/assets/apps/clappy-cat/03-glowcap-grove.webp" alt="Clappy Cat gameplay in Glowcap Grove with Bengal cat" width="720" height="1564"></figure>
<figure><img src="/assets/apps/clappy-cat/04-level-map.webp" alt="The Clappy Cat level map for the Home Turf area and seasonal holiday levels" width="720" height="1564"></figure>
<figure><img src="/assets/apps/clappy-cat/05-cats.webp" alt="The Clappy Cat cats screen showing playable cats and their abilities" width="720" height="1564"></figure>
<figure><img src="/assets/apps/clappy-cat/06-moon.webp" alt="Clappy Cat gameplay on the Moon with Astro Cat" width="720" height="1564"></figure>
<figure><img src="/assets/apps/clappy-cat/07-christmas-market.webp" alt="Clappy Cat seasonal gameplay at the Christmas market with Santa Claws" width="720" height="1564"></figure>
</div></section>
<section class="app-info"><div class="in app-prose">
<h2>One tap. That's the whole game.</h2>
<p>Bugs fly in from the right. Tap to jump, and clap each bug before it gets past. Time the clap: tap as a low bug arrives, and tap earlier for a high one. Every bug that gets past costs one of three lives.</p>
<h2>154 levels. 17 areas.</h2>
<p>Start in the garden. End up in space. A garden, a pirate ship, the ocean floor, Wonderland, the Moon and an alien invasion of Earth. Each area has its own look, creatures and music.</p>
<h2>Almost every level brings a new bug.</h2>
<p>There are 177 kinds of bug, and almost every level brings a new one with a habit to learn. Bees hover. Fireflies go dark between blinks. The grasshopper waits, then leaps.</p>
<h2>26 cats. 19 standard, 7 holiday.</h2>
<p>The hero is a tabby who walks on his hind legs. The other cats each change how the game plays: Tuxedo has a wider clap, Calico has 4 lives, and Lucky Cat has 9. Holiday levels and cats turn up in season and leave when it ends.</p>
<h2>The story</h2>
<p>He asked for two hours of sleep. The flies said no. So he stands up on his hind legs and vows to clap every bug. The story is told in short comics.</p>
<h2>Links</h2>
<ul class="app-links">
<li><a href="https://clappycat.com">Official website: clappycat.com</a></li>
<li><a href="https://clappycat.com/support/">Support</a></li>
<li><a href="https://clappycat.com/privacy/">Privacy policy</a></li>
<li>Questions: <a href="mailto:support@clappycat.com">support@clappycat.com</a></li>
</ul>
</div></section>""",
    },
    {
        "slug": "winnow",
        "name": "Winnow: Word Duel",
        "tagline": "Take turns shrinking the dictionary until your opponent can't name a word.",
        "status": "coming-soon",
        "platform": "iPhone",
        "sections": T("winnow/page.html"),
        "privacy": T("winnow/privacy.html"),
        "terms": T("winnow/terms.html"),
        "support": T("winnow/support.html"),
    },
    {
        "slug": "lamplight-mine",
        "name": "Lamplight Mine",
        "tagline": "A side-on dig for gems: sound the rock, free each gem without cracking it, and decide how deep to push.",
        "status": "coming-soon",
        "platform": "iPhone",
        "sections": T("lamplight-mine/page.html"),
        "privacy": T("lamplight-mine/privacy.html"),
        "terms": T("lamplight-mine/terms.html"),
        "support": T("lamplight-mine/support.html"),
    },
    {
        "slug": "phi-bloom",
        "name": "Phi Bloom",
        "tagline": "Tap on the golden angle. Plant each seed 137.5° from the last and grow real Fibonacci spirals, one tap at a time.",
        "status": "live",
        "platform": "iPhone",
        # Verified live via https://itunes.apple.com/lookup?id=6847935787 on December 17, 2026.
        "store_url": "https://apps.apple.com/us/app/phi-bloom/id6847935787",
        # The sections below are a full landing page (hero included), so the default app intro is skipped.
        "landing": True,
        "landing_desc": "Tap on the golden angle. Four rhythm games grown from φ: Bloom is free, and Nautilus, Galaxy and Helix unlock with a one-time purchase",
        "extra_css": "/assets/apps/phi-bloom/phi-bloom-1-1.css?v=1",
        "sections": T("phi-bloom/page.html"),
        "privacy": T("phi-bloom/privacy.html"),
        "terms": T("phi-bloom/terms.html"),
        "support": T("phi-bloom/support.html"),
    },
    {
        "slug": "nap-spots",
        "name": "Nap Spots",
        "tagline": "A cozy cat logic puzzle: one cat in every row, column and cushion, and no two cats touching.",
        "status": "coming-soon",
        "platform": "iPhone",
        "sections": T("nap-spots/page.html"),
        "privacy": T("nap-spots/privacy.html"),
        "terms": T("nap-spots/terms.html"),
        "support": T("nap-spots/support.html"),
    },
]

DEMO = [{"slug": "demo", "name": "Demo App", "tagline": "Preview only.", "status": "coming-soon", "platform": "iPhone",
         "privacy": "<p>Demo privacy text.</p>", "terms": "<p>Demo terms text.</p>", "support": "<p>Demo support text.</p>"}]

esc = html.escape
SUB = {"privacy": "Privacy policy", "terms": "Terms of use", "support": "Support"}


def validate(apps):
    seen = set()
    for a in apps:
        for k in ("slug", "name", "tagline", "status", "platform"):
            if not a.get(k):
                raise SystemExit("App entry is missing %r: %r" % (k, a))
        if a["slug"] in seen:
            raise SystemExit("Duplicate slug " + a["slug"])
        seen.add(a["slug"])
        if a["status"] == "live" and not a.get("store_url"):
            raise SystemExit("%s is live but has no store_url" % a["name"])


def status(a):
    return ("Available on " if a["status"] == "live" else "Coming soon to ") + a["platform"]


def shell_top(title, desc, path, body, robots="", extra_head="", jsonld="", og_type="website", twitter_card="summary"):
    extra = extra_head
    if extra and not extra.startswith("\n"):
        extra = "\n" + extra
    ld = ("\n" + jsonld) if jsonld else ""
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%(t)s</title>
<meta name="description" content="%(d)s">
<link rel="canonical" href="%(u)s">
<meta property="og:type" content="%(og)s">
<meta property="og:site_name" content="%(n)s">
<meta property="og:title" content="%(t)s">
<meta property="og:description" content="%(d)s">
<meta property="og:url" content="%(u)s">
<meta name="twitter:card" content="%(tw)s">
<meta name="twitter:title" content="%(t)s">
<meta name="twitter:description" content="%(d)s">
<meta name="theme-color" content="#f7f4ee">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="Minimal Style Publishing Blog" href="https://minimalstylepublishing.com/blog/rss.xml">
<link rel="preload" href="/assets/fonts/newsreader.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css?v=%(v)s">%(x)s%(r)s%(ld)s
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="head"><div class="in">
<a class="word" href="/" aria-label="%(n)s, home"><img class="mark" src="/favicon.svg" alt="" width="34" height="34"><span class="word-t"><b>Minimal</b> Style Publishing</span></a>
<nav aria-label="Main"><a href="/#apps">Apps</a><a href="/blog/">Blog</a><a href="/contact/">Contact</a></nav>
</div></header>
<main id="main">
%(b)s</main>
<footer class="foot"><div class="in">
<div class="foot-brand"><img class="mark" src="/favicon.svg" alt="" width="30" height="30"><div><p class="foot-name">%(n)s</p><p class="foot-copy">&copy; %(y)s %(n)s</p></div></div>
<nav aria-label="Footer"><a href="/#apps">Apps</a><a href="/blog/">Blog</a><a href="/privacy/">Privacy</a><a href="/contact/">Contact</a><a href="mailto:%(e)s">%(e)s</a></nav>
</div></footer>
</body>
</html>
""" % {"t": esc(title), "d": esc(desc), "u": SITE + path, "n": NAME, "v": CSS_V, "r": robots, "b": body, "y": YEAR, "e": EMAIL,
       "x": extra, "ld": ld, "og": og_type, "tw": twitter_card}


def icon_img(a, cls, size):
    return '<img class="%s" src="/assets/apps/%s/icon.webp" alt="" width="%d" height="%d">' % (cls, a["slug"], size, size)


def badge(a):
    live = a["status"] == "live"
    return '<span class="badge %s">%s</span>' % ("is-live" if live else "is-soon", esc(status(a)))


def store_btn(a, cls="btn", label=None):
    label = label or ("Download on the App Store" if a["slug"] in ("clappy-cat", "phi-bloom") else "View on the App Store")
    return '<a class="%s" href="%s">%s<span>%s</span></a>' % (cls, esc(a["store_url"]), APPLE_SVG, label)


def app_card(a):
    slug = a["slug"]
    shot = SHOWCASE.get(slug)
    media = ""
    if shot:
        media = ('<a class="card-shot" href="/apps/%s/" tabindex="-1" aria-hidden="true">'
                 '<img src="%s" alt="" width="%d" height="%d" loading="lazy"></a>' % (slug, shot[0], shot[2], shot[3]))
    actions = []
    if a.get("store_url"):
        actions.append(store_btn(a, "btn btn-sm", "App Store"))
    actions.append('<a class="btn btn-sm %s" href="/apps/%s/">Learn more<span class="arr" aria-hidden="true">&rarr;</span></a>'
                   % ("" if not a.get("store_url") else "alt", slug))
    if a.get("site"):
        actions.append('<a class="card-link" href="%s">Website<span class="arr" aria-hidden="true">&nearr;</span></a>' % esc(a["site"]))
    return """<li class="card">
<div class="card-body">
<div class="card-head">%(icon)s<div class="card-title"><h3><a href="/apps/%(s)s/">%(n)s</a></h3>%(b)s</div></div>
<p class="card-tag">%(t)s</p>
<p class="card-actions">%(a)s</p>
</div>
%(m)s
</li>""" % {"icon": icon_img(a, "card-icon", 64), "s": slug, "n": esc(a["name"]), "b": badge(a),
            "t": esc(a["tagline"]), "a": " ".join(actions), "m": media}


def home(apps, posts=None):
    if apps:
        block = '<ul class="cards">\n%s\n</ul>' % "\n".join(app_card(a) for a in apps)
    else:
        block = """<div class="soon"><p class="soon-t">First releases coming soon</p>
<p>Our first games and apps are on the way. They will be listed here when they are ready.</p></div>"""
    by = {a["slug"]: a for a in apps}
    fan = []
    for i, slug in enumerate(HERO_SHOTS):
        if slug in by and slug in SHOWCASE:
            src, alt, w, h = SHOWCASE[slug]
            fan.append('<figure class="fan-shot fan-%d"><img src="%s" alt="%s" width="%d" height="%d"></figure>' % (i + 1, src, esc(alt), w, h))
    live = sum(1 for a in apps if a["status"] == "live")
    body = """<section class="hero"><div class="in hero-grid">
<div class="hero-copy">
<p class="eyebrow">Independent game studio</p>
<h1>Simple, polished <em>mobile games</em> and apps.</h1>
<p class="lead">Minimal Style Publishing is a small independent publisher of simple, polished mobile games and apps, made with care for iPhone.</p>
<p class="row"><a class="btn" href="#apps">Explore our apps<span class="arr" aria-hidden="true">&darr;</span></a><a class="btn alt" href="/contact/">Get in touch</a></p>
</div>
<div class="hero-fan" aria-label="Screenshots from our games">
%(fan)s
</div>
</div></section>
<section class="apps-sec" id="apps"><div class="in">
<div class="sec-head"><div><p class="eyebrow">The catalog</p><h2>Our apps</h2></div><p class="sec-count">%(n)d apps &middot; %(l)d available now</p></div>
%(block)s
</div></section>
%(blog)s
<section class="studio"><div class="in studio-grid">
<div><p class="eyebrow">About the studio</p><h2>Small studio, careful games.</h2></div>
<div class="studio-copy"><p>Every game we publish is built around one clear idea and made to feel good in the hand. Questions, support requests and press enquiries are always welcome.</p>
<p class="row"><a class="btn alt" href="mailto:%(e)s">%(e)s</a></p></div>
</div></section>
""" % {"fan": "\n".join(fan), "n": len(apps), "l": live, "block": block, "e": EMAIL, "blog": home_blog(posts or [])}
    return shell_top("Minimal Style Publishing", "Minimal Style Publishing is a small independent publisher of simple, polished mobile games and apps.", "/", body)


def home_blog(posts):
    if not posts:
        return ""
    items = []
    for p in posts[:3]:
        items.append(
            '<li><p class="blog-card-meta"><time datetime="%s">%s</time></p>'
            '<h3><a href="%s">%s</a></h3><p>%s</p></li>'
            % (p["date"], bloglib.pretty_date(p["date"]), p["path"], esc(p["title"]), esc(p["description"]))
        )
    return """<section class="home-blog"><div class="in">
<div class="sec-head"><div><p class="eyebrow">Journal</p><h2>From the blog</h2></div>
<p class="sec-count"><a href="/blog/">All articles</a></p></div>
<ul class="home-blog-list">
%s
</ul>
</div></section>
""" % "\n".join(items)


def sub_links(a, cls="plain"):
    sub = ['<li><a href="/apps/%s/%s/">%s</a></li>' % (a["slug"], k, SUB[k]) for k in SUB if a.get(k)]
    return '<ul class="%s">%s</ul>' % (cls, "".join(sub)) if sub else ""


def app_page(a):
    if a.get("landing"):
        # landing_desc lets a custom landing page set its own meta description without changing the home-page card tagline.
        desc = a.get("landing_desc", a["tagline"])
        html = shell_top("%s | %s" % (a["name"], NAME), "%s. Published by %s." % (desc, NAME), "/apps/%s/" % a["slug"], a.get("sections", ""))
        if a.get("extra_css"):
            html = html.replace("</head>", '<link rel="stylesheet" href="%s">\n</head>' % a["extra_css"], 1)
        return html
    ext = []
    if a.get("store_url"):
        ext.append(store_btn(a))
    if a.get("site"):
        ext.append('<a class="btn alt" href="%s">Visit website<span class="arr" aria-hidden="true">&nearr;</span></a>' % esc(a["site"]))
    shot = SHOWCASE.get(a["slug"])
    art = ""
    if shot:
        art = ('<figure class="app-hero-shot"><img src="%s" alt="%s" width="%d" height="%d"></figure>'
               % (shot[0], esc(shot[1]), shot[2], shot[3]))
    body = """<section class="intro app-hero"><div class="in app-hero-grid%(na)s">
<div class="app-hero-copy">
<p class="crumb"><a href="/#apps"><span aria-hidden="true">&larr;</span> All apps</a></p>
<div class="app-id">%(icon)s<div>
%(badge)s
<h1>%(name)s</h1>
</div></div>
<p class="lead">%(tag)s</p>
%(ext)s
%(sub)s
</div>
%(art)s
</div></section>
""" % {"na": "" if art else " no-art", "icon": icon_img(a, "app-icon", 96), "badge": badge(a), "name": esc(a["name"]),
       "tag": esc(a["tagline"]), "ext": '<p class="row">%s</p>' % " ".join(ext) if ext else "",
       "sub": sub_links(a), "art": art}
    body += a.get("sections", "")
    return shell_top("%s | %s" % (a["name"], NAME), "%s. Published by %s." % (a["tagline"], NAME), "/apps/%s/" % a["slug"], body)


def sub_page(a, k):
    others = ['<li><a href="/apps/%s/%s/"%s>%s</a></li>' % (a["slug"], o, ' aria-current="page"' if o == k else "", SUB[o]) for o in SUB if a.get(o)]
    body = """<section class="intro doc-hero"><div class="in">
<p class="crumb"><a href="/apps/%(s)s/"><span aria-hidden="true">&larr;</span> %(n)s</a></p>
<div class="doc-id">%(icon)s<div><p class="eyebrow">%(n)s</p><h1>%(k)s</h1></div></div>
</div></section>
<section class="text"><div class="in doc-grid">
<nav class="doc-nav" aria-label="%(n)s pages"><p class="doc-nav-t">%(n)s</p><ul><li><a href="/apps/%(s)s/">Overview</a></li>%(o)s</ul></nav>
<div class="prose">
%(body)s
<p class="doc-q">Questions? Email <a href="mailto:%(e)s">%(e)s</a>.</p>
</div>
</div></section>
""" % {"s": a["slug"], "n": esc(a["name"]), "icon": icon_img(a, "doc-icon", 64), "k": SUB[k], "o": "".join(others), "body": a[k], "e": EMAIL}
    return shell_top("%s: %s | %s" % (a["name"], SUB[k].lower(), NAME), "%s for %s." % (SUB[k], a["name"]), "/apps/%s/%s/" % (a["slug"], k), body)


def privacy(apps):
    pol = []
    for a in apps:
        if a.get("privacy"):
            pol.append('<li><a href="/apps/%s/privacy/">%s</a></li>' % (a["slug"], esc(a["name"])))
        elif a.get("privacy_url"):
            pol.append('<li><a href="%s">%s</a></li>' % (esc(a["privacy_url"]), esc(a["name"])))
    apps_part = ("<p>Policies for individual apps:</p><ul>%s</ul>" % "".join(pol)) if pol else "<p>Our first apps are not out yet. Each one will link to its own privacy policy when it is listed.</p>"
    body = """<section class="intro doc-hero"><div class="in">
<p class="eyebrow">Minimal Style Publishing</p>
<h1>Privacy</h1>
<p class="lead">This website collects nothing about you.</p>
</div></section>
<section class="text"><div class="in"><div class="prose">
<h2>This website</h2>
<p>The site has no accounts, forms, cookies, analytics, advertising or trackers. We do not collect, store or sell personal information about visitors. It loads no scripts and no fonts or files from other companies.</p>
<p>The site is hosted by GitHub Pages. As with any web host, GitHub may keep standard server logs, such as IP addresses, when pages are requested. We do not receive or use those logs. See <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub's privacy statement</a>.</p>
<h2>Email</h2>
<p>If you email <a href="mailto:%(e)s">%(e)s</a>, we use your address and message only to reply to you.</p>
<h2>Our apps</h2>
<p>This policy covers only this website. Each app has its own privacy policy, and that policy governs the app.</p>
%(apps)s
<h2>Changes</h2>
<p>If this policy changes, the new version will be posted here. Last updated %(u)s.</p>
</div></div></section>
""" % {"e": EMAIL, "apps": apps_part, "u": UPDATED}
    return shell_top("Privacy | " + NAME, "Privacy policy for the Minimal Style Publishing website.", "/privacy/", body)


def contact():
    body = """<section class="intro page-hero"><div class="in">
<p class="eyebrow">Contact</p>
<h1>Say hello.</h1>
<p class="lead">Questions, support requests and press enquiries: send us an email.</p>
<div class="contact-card">
<p class="contact-k">Email</p>
<a class="contact-mail" href="mailto:%(e)s">%(e)s</a>
<p class="contact-note">We read every message and reply as soon as we can.</p>
<p class="row"><a class="btn" href="mailto:%(e)s">Write an email<span class="arr" aria-hidden="true">&rarr;</span></a></p>
</div>
</div></section>
""" % {"e": EMAIL}
    return shell_top("Contact | " + NAME, "Contact Minimal Style Publishing.", "/contact/", body)


def notfound():
    body = """<section class="intro page-hero"><div class="in">
<p class="eyebrow">404</p>
<h1>Page not found</h1>
<p class="lead">There is nothing at this address.</p>
<p class="row"><a class="btn" href="/">Back to the home page</a></p>
</div></section>
"""
    return shell_top("Page not found | " + NAME, "Page not found.", "/404.html", body, '\n<meta name="robots" content="noindex">')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=ROOT)
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()
    out = os.path.abspath(args.out)
    apps = APPS + (DEMO if args.demo else [])
    validate(apps)
    if out != ROOT:
        for item in os.listdir(ROOT):
            if item in (".git", "tools"):
                continue
            s, d = os.path.join(ROOT, item), os.path.join(out, item)
            os.makedirs(out, exist_ok=True)
            shutil.copytree(s, d, dirs_exist_ok=True) if os.path.isdir(s) else shutil.copy2(s, d)
    urls = []

    def w(rel, text, listed=False):
        p = os.path.join(out, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
        if listed:
            urls.append("/" + rel[:-len("index.html")])
        print("  wrote", rel)

    posts = bloglib.load_posts(os.path.join(ROOT, "blog", "posts"))
    apps_by_slug = {a["slug"]: a for a in apps}

    w("index.html", home(apps, posts), True)
    w("privacy/index.html", privacy(apps), True)
    w("contact/index.html", contact(), True)
    w("404.html", notfound())
    for a in apps:
        w("apps/%s/index.html" % a["slug"], app_page(a), True)
        for k in SUB:
            if a.get(k):
                w("apps/%s/%s/index.html" % (a["slug"], k), sub_page(a, k), True)

    w("blog/index.html", shell_top(
        "Blog | " + NAME, bloglib.BLOG_DESC, "/blog/", bloglib.index_body(posts),
        extra_head=bloglib.extra_head_blog("index"), jsonld=bloglib.index_jsonld(posts)), True)
    keep = set()
    for p in posts:
        keep.add(p["slug"])
        twitter = "summary_large_image" if p.get("image") else "summary"
        extra = bloglib.extra_head_blog("article", p)
        # extra_head_blog already emits og:type and twitter:card for articles; drop the duplicates from the shell defaults by leaving extra after them.
        w("blog/%s/index.html" % p["slug"], shell_top(
            "%s | %s" % (p["title"], NAME), p["description"], p["path"],
            bloglib.article_body(p, apps_by_slug),
            extra_head=extra, jsonld=bloglib.article_jsonld(p, apps_by_slug),
            og_type="article", twitter_card=twitter), True)
    blog_root = os.path.join(out, "blog")
    if os.path.isdir(blog_root):
        for name in os.listdir(blog_root):
            path = os.path.join(blog_root, name)
            if os.path.isdir(path) and name not in keep and name != "posts":
                shutil.rmtree(path)
                print("  removed stale", "blog/" + name)
    w("blog/rss.xml", bloglib.rss(posts))
    w("llms.txt", bloglib.llms_txt(apps, posts))
    w("app-ads.txt", ADS)
    w("robots.txt", bloglib.robots_txt())
    w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n'
      % "".join("  <url><loc>%s%s</loc></url>\n" % (SITE, u) for u in urls))


if __name__ == "__main__":
    main()
