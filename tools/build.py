#!/usr/bin/env python3
"""Builds the Minimal Style Publishing website (plain static HTML).

  python3 tools/build.py                      write pages into the repo root
  python3 tools/build.py --out DIR [--demo]   write a preview copy elsewhere (--demo adds a fake app)

ADDING AN APP: append one dict to APPS and rerun. Fields:
  slug, name, tagline, status ("coming-soon" or "live"), platform
  store_url  real store link; required when status is "live"; never guess one
  site       the app's own website, if it has one (optional)
  privacy, terms, support   HTML text for that page. A sub-page at /apps/<slug>/<page>/
                            is built only when its text is supplied here.
No text is ever generated for you, so no legal page can appear without real wording.
"""
import argparse, html, os, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://minimalstylepublishing.com"
NAME = "Minimal Style Publishing"
EMAIL = "support@minimalstylepublishing.com"
YEAR = 2026
UPDATED = "December 15, 2026"
CSS_V = "5"
ADS = "google.com, pub-6975433244908534, DIRECT, f08c47fec0942fa0\n"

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
        # Extra content for this app's own page. Images in assets/apps/clappy-cat/ are real game screenshots.
        "sections": """<section class="app-shots" aria-label="Screenshots"><div class="in shots">
<figure><img src="/assets/apps/clappy-cat/01-garden.webp" alt="Clappy Cat gameplay in the garden: the tabby cat clapping a fly" width="720" height="1561"></figure>
<figure><img src="/assets/apps/clappy-cat/03-pirate-ship.webp" alt="Clappy Cat gameplay on the pirate ship" width="720" height="1561"></figure>
<figure><img src="/assets/apps/clappy-cat/09-level-map.webp" alt="The Clappy Cat level map for the Home Turf area" width="720" height="1561"></figure>
<figure><img src="/assets/apps/clappy-cat/10-cats.webp" alt="The Clappy Cat cats screen" width="720" height="1561"></figure>
<figure><img src="/assets/apps/clappy-cat/12-comic-two-hours-of-sleep.webp" alt="A Clappy Cat comic: the cat says, Two hours of sleep. That is ALL I ask." width="720" height="1557"></figure>
<figure><img src="/assets/apps/clappy-cat/04-moon-astro-cat.webp" alt="Clappy Cat gameplay on the Moon with Astro Cat" width="720" height="1561"></figure>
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


def shell_top(title, desc, path, body, robots=""):
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%(t)s</title>
<meta name="description" content="%(d)s">
<link rel="canonical" href="%(u)s">
<meta property="og:type" content="website">
<meta property="og:site_name" content="%(n)s">
<meta property="og:title" content="%(t)s">
<meta property="og:description" content="%(d)s">
<meta property="og:url" content="%(u)s">
<meta name="twitter:card" content="summary">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/style.css?v=%(v)s">%(r)s
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="head"><div class="in">
<a class="word" href="/" aria-label="%(n)s, home"><span>Minimal</span> Style Publishing</a>
<nav aria-label="Main"><a href="/#apps">Apps</a><a href="/contact/">Contact</a></nav>
</div></header>
<main id="main">
%(b)s</main>
<footer class="foot"><div class="in">
<p>&copy; %(y)s %(n)s</p>
<nav aria-label="Footer"><a href="/privacy/">Privacy</a><a href="/contact/">Contact</a></nav>
</div></footer>
</body>
</html>
""" % {"t": esc(title), "d": esc(desc), "u": SITE + path, "n": NAME, "v": CSS_V, "r": robots, "b": body, "y": YEAR}


def app_row(a):
    sub = [k for k in SUB if a.get(k)]
    links = ['<a href="/apps/%s/">Details</a>' % a["slug"]]
    if a.get("store_url"):
        links.append('<a href="%s">App Store</a>' % esc(a["store_url"]))
    if a.get("site"):
        links.append('<a href="%s">Website</a>' % esc(a["site"]))
    return """<li class="app"><div><h3><a href="/apps/%s/">%s</a></h3><p class="tag">%s</p><p>%s</p></div><p class="links">%s</p></li>""" % (
        a["slug"], esc(a["name"]), esc(status(a)), esc(a["tagline"]), " ".join(links))


def home(apps):
    if apps:
        block = '<ul class="apps">\n%s\n</ul>' % "\n".join(app_row(a) for a in apps)
    else:
        block = """<div class="soon"><p class="soon-t">First releases coming soon</p>
<p>Our first games and apps are on the way. They will be listed here when they are ready.</p></div>"""
    body = """<section class="intro"><div class="in">
<p class="eyebrow">Independent publisher</p>
<h1>Simple, polished mobile games and apps.</h1>
<p class="lead">Minimal Style Publishing is a small independent publisher of simple, polished mobile games and apps.</p>
</div></section>
<section class="apps-sec" id="apps"><div class="in">
<h2>Our apps</h2>
%s
</div></section>
""" % block
    return shell_top("Minimal Style Publishing", "Minimal Style Publishing is a small independent publisher of simple, polished mobile games and apps.", "/", body)


def app_page(a):
    if a.get("landing"):
        return shell_top("%s | %s" % (a["name"], NAME), "%s. Published by %s." % (a["tagline"], NAME), "/apps/%s/" % a["slug"], a.get("sections", ""))
    sub = ['<li><a href="/apps/%s/%s/">%s</a></li>' % (a["slug"], k, SUB[k]) for k in SUB if a.get(k)]
    ext = []
    if a.get("store_url"):
        ext.append('<a class="btn" href="%s">%s</a>' % (esc(a["store_url"]), "Download on the App Store" if a["slug"] == "clappy-cat" else "View on the App Store"))
    if a.get("site"):
        ext.append('<a class="btn alt" href="%s">Visit website</a>' % esc(a["site"]))
    body = """<section class="intro"><div class="in">
<p class="crumb"><a href="/#apps">All apps</a></p>
<p class="eyebrow">%s</p>
<h1>%s</h1>
<p class="lead">%s</p>
%s%s
</div></section>
""" % (esc(status(a)), esc(a["name"]), esc(a["tagline"]),
       '<p class="row">%s</p>' % " ".join(ext) if ext else "",
       '<ul class="plain">%s</ul>' % "".join(sub) if sub else "")
    body += a.get("sections", "")
    return shell_top("%s | %s" % (a["name"], NAME), "%s. Published by %s." % (a["tagline"], NAME), "/apps/%s/" % a["slug"], body)


def sub_page(a, k):
    body = """<section class="intro"><div class="in">
<p class="crumb"><a href="/apps/%s/">%s</a></p>
<h1>%s</h1>
</div></section>
<section class="text"><div class="in prose">
%s
<p>Questions? Email <a href="mailto:%s">%s</a>.</p>
</div></section>
""" % (a["slug"], esc(a["name"]), SUB[k], a[k], EMAIL, EMAIL)
    return shell_top("%s: %s | %s" % (a["name"], SUB[k].lower(), NAME), "%s for %s." % (SUB[k], a["name"]), "/apps/%s/%s/" % (a["slug"], k), body)


def privacy(apps):
    pol = []
    for a in apps:
        if a.get("privacy"):
            pol.append('<li><a href="/apps/%s/privacy/">%s</a></li>' % (a["slug"], esc(a["name"])))
        elif a.get("privacy_url"):
            pol.append('<li><a href="%s">%s</a></li>' % (esc(a["privacy_url"]), esc(a["name"])))
    apps_part = ("<p>Policies for individual apps:</p><ul>%s</ul>" % "".join(pol)) if pol else "<p>Our first apps are not out yet. Each one will link to its own privacy policy when it is listed.</p>"
    body = """<section class="intro"><div class="in">
<h1>Privacy</h1>
<p class="lead">This website collects nothing about you.</p>
</div></section>
<section class="text"><div class="in prose">
<h2>This website</h2>
<p>The site has no accounts, forms, cookies, analytics, advertising or trackers. We do not collect, store or sell personal information about visitors. It loads no scripts and no fonts or files from other companies.</p>
<p>The site is hosted by GitHub Pages. As with any web host, GitHub may keep standard server logs, such as IP addresses, when pages are requested. We do not receive or use those logs. See <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub's privacy statement</a>.</p>
<h2>Email</h2>
<p>If you email <a href="mailto:%s">%s</a>, we use your address and message only to reply to you.</p>
<h2>Our apps</h2>
<p>This policy covers only this website. Each app has its own privacy policy, and that policy governs the app.</p>
%s
<h2>Changes</h2>
<p>If this policy changes, the new version will be posted here. Last updated %s.</p>
</div></section>
""" % (EMAIL, EMAIL, apps_part, UPDATED)
    return shell_top("Privacy | " + NAME, "Privacy policy for the Minimal Style Publishing website.", "/privacy/", body)


def contact():
    body = """<section class="intro"><div class="in">
<h1>Contact</h1>
<p class="lead">Questions, support requests and press enquiries: send us an email.</p>
<p class="row"><a class="btn" href="mailto:%s">%s</a></p>
</div></section>
""" % (EMAIL, EMAIL)
    return shell_top("Contact | " + NAME, "Contact Minimal Style Publishing.", "/contact/", body)


def notfound():
    body = """<section class="intro"><div class="in">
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

    w("index.html", home(apps), True)
    w("privacy/index.html", privacy(apps), True)
    w("contact/index.html", contact(), True)
    w("404.html", notfound())
    for a in apps:
        w("apps/%s/index.html" % a["slug"], app_page(a), True)
        for k in SUB:
            if a.get(k):
                w("apps/%s/%s/index.html" % (a["slug"], k), sub_page(a, k), True)
    w("app-ads.txt", ADS)
    w("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITE)
    w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n'
      % "".join("  <url><loc>%s%s</loc></url>\n" % (SITE, u) for u in urls))


if __name__ == "__main__":
    main()
