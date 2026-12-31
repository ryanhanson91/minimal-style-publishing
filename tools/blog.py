#!/usr/bin/env python3
"""Blog generator for Minimal Style Publishing.

Posts live in blog/posts/*.md. tools/build.py writes the article pages,
/blog/, /blog/rss.xml, sitemap.xml, robots.txt and llms.txt, and adds the
Blog link to the rest of the hand-maintained site.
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
    "Notes from Minimal Style Publishing on its iPhone games and apps: how they play, "
    "what is live on the App Store, and what is coming soon."
)
CSS_V = "9"
GA_ID_RE = re.compile(r"^G-[A-Za-z0-9]+$")
_GA_WARNED = set()

# Optional footer badge. Paste the free "Featured on Adsly" snippet here when
# Adsly issues it, then run python3 tools/build.py. Leave this empty until then.
# An empty string keeps a placeholder in the footer and shows no badge.
adslyBadgeHtml = ""
ADSLY_START = "<!-- adslyBadgeHtml:start -->"
ADSLY_END = "<!-- adslyBadgeHtml:end -->"
COZY_PICKS_HREF = "/cozy-cat-picks/"
CLAPPY_SITE = "https://clappycat.com"
TALLY_SITE = "https://tallyforcalies.com"
ARCADE_SITE = "https://webgames.minimalstylepublishing.com"
ECO_START = "<!-- ecosystemNav:start -->"
ECO_END = "<!-- ecosystemNav:end -->"

esc = html.escape

# Edit assets/sponsors.js to change the cards. These snippets only place the empty slot.
SPONSOR_SCRIPTS = (
    '<script src="/assets/sponsors.js" defer></script>\n'
    '<script src="/assets/sponsor-slot.js" defer></script>\n'
)


def _repo_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _site_config():
    path = os.path.join(_repo_root(), "site.config.json")
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def ga_measurement_id():
    """GA4 Measurement ID, or "" when analytics must not render.

    GA_MEASUREMENT_ID and NEXT_PUBLIC_GA_MEASUREMENT_ID win when set.
    Otherwise site.config.json "gaMeasurementId" is used. Anything that is
    not a G- ID renders nothing.
    """
    source = ""
    raw = ""
    for key in ("GA_MEASUREMENT_ID", "NEXT_PUBLIC_GA_MEASUREMENT_ID"):
        val = os.environ.get(key, "").strip()
        if val:
            source, raw = key, val
            break
    if not source:
        raw = str(_site_config().get("gaMeasurementId") or "").strip()
        source = "site.config.json"
    if not raw:
        return ""
    if GA_ID_RE.fullmatch(raw):
        return raw
    if source not in _GA_WARNED:
        _GA_WARNED.add(source)
        print("  warning: %s is %r, not a GA4 id (G-...). Analytics stays off." % (source, raw))
    return ""


def ga_head_html():
    mid = ga_measurement_id()
    if not mid:
        return ""
    safe = esc(mid, quote=True)
    return (
        "\n<!-- msp-ga:start -->\n"
        '<script async src="https://www.googletagmanager.com/gtag/js?id=' + safe + '"></script>\n'
        '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}'
        'gtag("js",new Date());gtag("config","' + safe + '");</script>\n'
        "<!-- msp-ga:end -->"
    )


def sponsor_aside_html():
    return (
        '<aside class="sponsor-slot" data-sponsor-slot hidden aria-label="Studio picks and an open sponsor spot"></aside>\n'
        + _sponsor_noscript()
    )


def sponsor_band_html():
    return (
        '<section class="sponsor-band" aria-label="Studio picks and an open sponsor spot"><div class="wrap">\n'
        '<div class="sponsor-slot" data-sponsor-slot hidden></div>\n'
        + _sponsor_noscript()
        + "</div></section>\n"
    )


def _sponsor_noscript():
    return (
        '<noscript><aside class="sponsor-slot" aria-label="Open sponsor spot">'
        '<a class="sponsor-card is-open" href="/advertise/">'
        '<span class="sponsor-mark" aria-hidden="true">+</span>'
        '<span class="sponsor-copy"><span class="sponsor-kicker">This spot is open</span>'
        "<strong>Your indie game or cat brand here — from $15/week</strong>"
        '<span class="sponsor-text">A featured week, a free AdSwap, or a Cozy Cat Picks slot.</span>'
        '<span class="sponsor-cta">See the spots</span></span></a></aside></noscript>\n'
    )

# Current catalog, taken from the studio home page and each app page.
APPS = [
    {"slug": "clappy-cat", "name": "Clappy Cat", "kind": "One-tap timing game", "status": "live",
     "tagline": "Tap to jump. Clap the bug. A one-tap arcade game with 262 levels, 26 cats and one cat who just wants two hours of sleep.",
     "store_url": "https://apps.apple.com/app/id6788900569",
     "image": "/assets/apps/clappy-cat/20-garden-sunny.webp",
     "privacy": "https://clappycat.com/privacy/",
     "support": "https://clappycat.com/support/",
     "site": "https://clappycat.com"},
    {"slug": "phi-bloom", "name": "Phi Bloom", "kind": "Rhythm game", "status": "live",
     "tagline": "Tap on the golden angle. Plant each seed 137.5° from the last and grow real Fibonacci spirals, one tap at a time.",
     "store_url": "https://apps.apple.com/app/id6847935787",
     "image": "/assets/apps/phi-bloom/03-bloom.webp"},
    {"slug": "nappy-cat", "name": "Nappy Cat", "kind": "Cozy logic puzzle", "status": "live",
     "tagline": "A cozy cat sudoku puzzle: one sleepy cat in every row, column and cushion, and no two cats touching.",
     "store_url": "https://apps.apple.com/app/id6847937350",
     "image": "/assets/apps/nappy-cat/01-home.webp"},
    {"slug": "block-party-smash", "name": "Block Party Smash", "kind": "Block puzzle", "status": "live",
     "tagline": "Place jewel-like blocks on the 8×8 board, clear rows and columns in chain-reaction combos, and take on a new themed daily board every day.",
     "store_url": "https://apps.apple.com/app/id6849725487",
     "image": "/assets/apps/block-party-smash/02-game.webp"},
    {"slug": "tidy-time-lane", "name": "Tidy Time Lane", "kind": "Cozy tidying puzzle", "status": "live",
     "tagline": "Tidy homes and shops down ten cozy streets, hear the story behind every object, and keep one treasure from each room for Bramble's burrow.",
     "store_url": "https://apps.apple.com/app/id6849665447",
     "image": "/assets/apps/tidy-time-lane/02-room.webp"},
    {"slug": "lamplight-mine", "name": "Lamplight Mine", "kind": "Digging adventure", "status": "live",
     "tagline": "Sound the rock, free each gem without cracking it, and decide how deep to push.",
     "store_url": "https://apps.apple.com/app/id6847919463",
     "image": "/assets/apps/lamplight-mine/01-mine.webp"},
    {"slug": "winnow", "name": "Winnow: Word Duel", "kind": "Word duel", "status": "live",
     "tagline": "Take turns shrinking the dictionary until your rival can't name a word.",
     "store_url": "https://apps.apple.com/app/id6847920323",
     "image": "/assets/apps/winnow/01-start.webp"},
    {"slug": "chaosdecide", "name": "ChaosDecide", "kind": "Decision maker", "status": "live",
     "tagline": "Can't decide? Let chaos decide. Spins, flips, rolls and draws for every time you just can't choose.",
     "store_url": "https://apps.apple.com/app/id6849664303",
     "image": "/assets/apps/chaosdecide/wheel.webp"},
    {"slug": "onething", "name": "OneThing", "kind": "Focus planner", "status": "live",
     "tagline": "See just one next step, with a tiny way to start. Break big projects into small steps and focus with a timer that learns your pace.",
     "store_url": "https://apps.apple.com/app/id6849198309",
     "image": "/assets/apps/onething/01-one-thing.webp"},
    {"slug": "the-deep", "name": "The Deep: Text Dungeon", "kind": "Text adventure roguelike", "status": "soon",
     "tagline": "No buttons. No menus. Type anything at all, from “sneak past the troll” to “suplex the zombie”, and the dungeon answers.",
     "image": "/assets/apps/the-deep/1-type-anything.webp"},
    {"slug": "tally", "name": "Tally for Cal'ies", "kind": "Calorie counter", "status": "soon",
     "tagline": "Snap a meal, scan a barcode or just type what you ate. Tally learns your usuals and keeps calorie counting quick.",
     "image": "/assets/apps/tally/01-today.webp",
     "site": "https://tallyforcalies.com"},
    {"slug": "storyweave", "name": "StoryWeave: Writing Studio", "kind": "Creative writing studio", "status": "soon",
     "tagline": "Capture ideas freely, then weave them into storyboards, timelines, characters and lore."},
    {"slug": "the-apprentice", "name": "Pip: Learning through Teaching", "kind": "Logic and sorting game", "status": "soon",
     "tagline": "Your child is the teacher. Kids sort cards, watch Pip guess the secret rule, and fix its mistakes.",
     "image": "/assets/apps/the-apprentice/01-home.webp"},
    {"slug": "sewpilot", "name": "SewPilot", "kind": "Sewing machine helper", "status": "soon",
     "tagline": "Point your iPhone at a sewing machine. SewPilot names the problem and plays the fix in 3D."},
    {"slug": "whole-wide-empire", "name": "Whole Wide Empire", "kind": "Strategy game", "status": "soon",
     "tagline": "Grow cities, march troops, and take every rival's capital."},
    {"slug": "squeaky-hinge", "name": "Squeaky Hinge: Repair Jobs", "kind": "Handyman jobs", "status": "soon",
     "tagline": "Price a job, send the estimate, do the work, and bill it."},
    {"slug": "stillroom", "name": "Stillroom: Home Apothecary", "kind": "Home remedies reference", "status": "soon",
     "tagline": "An educational home remedies reference. Planned for the United States only."},
    {"slug": "not-the-news", "name": "Not The News", "kind": "Civic news", "status": "soon",
     "tagline": "Truth without slant. Strictly neutral, fact-checked news on U.S. and local government, for iPhone and the web."},
    {"slug": "whole-wide-war", "name": "Whole Wide War", "kind": "Strategy game", "status": "soon",
     "tagline": "Real-time world domination. Sweep your finger across the map and whole armies march."},
    {"slug": "ark-keeper", "name": "Ark Keeper", "kind": "Noah's Ark story game", "status": "soon",
     "tagline": "Build the ark, win over the animals, keep them alive for a year afloat, then build a village on the new earth."},
    {"slug": "scrap-happy-quilting", "name": "Scrap Happy Quilting", "kind": "Quilting puzzle", "status": "soon",
     "tagline": "Drag a thread through patches of the same fabric to sew them, and finish a quilt ten levels at a time."},
    {"slug": "after-dessert", "name": "After Dessert: Date Night", "kind": "Date ideas and games for couples", "status": "soon",
     "tagline": "Date ideas and games for couples who are already together. Tonight's dinner comes with secret orders."},
    {"slug": "deepfall", "name": "Deepfall: Party Dungeon RPG", "kind": "Party dungeon crawler", "status": "soon",
     "tagline": "A party dungeon crawler in the spirit of the original Exile games."},
    {"slug": "by-hart", "name": "By Hart: Bible Verse Puzzle", "kind": "Bible word puzzle", "status": "soon",
     "tagline": "A daily Bible word puzzle that teaches you the verse. Step on the words in order and the deer crosses the river."},
    {"slug": "tidebound", "name": "Tidebound: Island Survival", "kind": "Island survival story", "status": "soon",
     "tagline": "A 3D shipwreck survival story: craft, fish, solve the island's puzzles, and earn the trust of the Ora village."},
    {"slug": "crooked-town", "name": "Crooked Town: Who's Lying?", "kind": "Game about reading people", "status": "soon",
     "tagline": "Everyone in Crooked Town follows a secret rule. Work it out, and you can walk out rich."},
    {"slug": "easy-budget", "name": "Easy Budget: Safe to Spend", "kind": "Budgeting app", "status": "soon",
     "tagline": "A zero-based budgeting app built around one number: safe to spend."},
    {"slug": "skill-assessor", "name": "Skill Assessor", "kind": "Skills assessment", "status": "soon",
     "tagline": "Take an assessment of your reasoning, skills, personality and interests, and see your profile."},
    {"slug": "adbridge", "name": "Adbridge", "kind": "Marketing planner", "status": "soon",
     "tagline": "Decide where to advertise, run free guerrilla marketing, and see what's working."},
]


def apps_by_slug():
    return {a["slug"]: a for a in APPS}


def app_privacy_url(app):
    return app.get("privacy") or "/apps/%s/privacy/" % app["slug"]


def app_support_url(app):
    return app.get("support") or "/apps/%s/support/" % app["slug"]


def abs_or_site(url):
    return url if url.startswith("http") else SITE + url


def parse_front_matter(text):
    if not text.startswith("---"):
        raise ValueError("Post must start with YAML front matter (---)")
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError("Unclosed front matter")
    return _parse_yaml(parts[1]), parts[2].lstrip("\n")


def _parse_yaml(block):
    meta = {}
    lines = block.splitlines()
    i = 0
    while i < len(lines):
        raw = lines[i]
        if not raw.strip() or raw.strip().startswith("#"):
            i += 1
            continue
        if raw.startswith((" ", "\t")):
            raise ValueError("Unexpected indent in front matter: %r" % raw)
        if ":" not in raw:
            raise ValueError("Expected key: value, got %r" % raw)
        key, rest = raw.split(":", 1)
        key, rest = key.strip(), rest.strip()
        if rest:
            meta[key] = _scalar(rest)
            i += 1
            continue
        items = []
        i += 1
        while i < len(lines) and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
            line = lines[i]
            if not line.strip():
                i += 1
                continue
            stripped = line.strip()
            if not stripped.startswith("- "):
                raise ValueError("Expected list item, got %r" % line)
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
        meta[key] = items
    return meta


def _scalar(value):
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        inner = value[1:-1]
        if value[0] == '"':
            inner = inner.replace('\\"', '"').replace("\\n", "\n")
        return inner
    return value


def load_posts(posts_dir):
    posts = []
    if not os.path.isdir(posts_dir):
        return posts
    for name in sorted(os.listdir(posts_dir)):
        if not name.endswith(".md") or name.startswith("."):
            continue
        with open(os.path.join(posts_dir, name), encoding="utf-8") as fh:
            meta, body = parse_front_matter(fh.read())
        posts.append(_normalize(meta, body, name))
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    slugs = [p["slug"] for p in posts]
    if len(slugs) != len(set(slugs)):
        raise SystemExit("Duplicate blog slug")
    return posts


def _normalize(meta, body, filename):
    for k in ("title", "description", "date", "tldr"):
        if not meta.get(k):
            raise SystemExit("%s is missing %r" % (filename, k))
    slug = meta.get("slug") or _slug_from_filename(filename)
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", str(slug)):
        raise SystemExit("Bad slug %r in %s" % (slug, filename))
    date = str(meta["date"])
    datetime.strptime(date, "%Y-%m-%d")
    updated = str(meta.get("updated") or date)
    datetime.strptime(updated, "%Y-%m-%d")
    games = meta.get("games") or []
    if isinstance(games, str):
        games = [g.strip() for g in games.split(",") if g.strip()]
    known = apps_by_slug()
    for slug_g in games:
        if slug_g not in known:
            raise SystemExit("%s references unknown game %r" % (filename, slug_g))
    faq = meta.get("faq") or []
    for item in faq:
        if not isinstance(item, dict) or not item.get("q") or not item.get("a"):
            raise SystemExit("%s has an incomplete FAQ item" % filename)
    return {
        "file": filename,
        "title": str(meta["title"]),
        "slug": str(slug),
        "description": str(meta["description"]),
        "date": date,
        "updated": updated,
        "tldr": str(meta["tldr"]),
        "games": games,
        "image": str(meta.get("image") or ""),
        "image_alt": str(meta.get("image_alt") or meta["title"]),
        "faq": faq,
        "cat_picks": _flag(meta.get("cat_picks")),
        "body": body,
        "path": "/blog/%s/" % slug,
        "url": SITE + "/blog/%s/" % slug,
    }


def _flag(value):
    return str(value or "").strip().lower() in ("yes", "true", "1")


def adsly_slot_html():
    badge = (adslyBadgeHtml or "").strip()
    inner = '<div class="foot-adsly">%s</div>' % badge if badge else ""
    return ADSLY_START + inner + ADSLY_END


def studio_footer_nav():
    return (
        '<a href="/#apps">Apps</a>'
        '<a href="/blog/">Blog</a>'
        '<a href="/tools/">Tools</a>'
        '<a href="/privacy/">Privacy</a>'
        '<a href="/advertise/">Advertise</a>'
        '<a href="/contact/">Contact</a>'
        '<a href="/copyright/">Copyright</a>'
        '<a href="%s">Cozy cat picks</a>'
        '<a href="mailto:%s">%s</a>'
    ) % (COZY_PICKS_HREF, EMAIL, EMAIL)


def ecosystem_nav_html():
    return (
        ECO_START
        + '<nav class="foot-eco" aria-label="Studio sites">'
        + '<a href="%s" rel="noopener">Clappy Cat</a>' % CLAPPY_SITE
        + '<a href="%s" rel="noopener">Tally for Cal&rsquo;ies</a>' % TALLY_SITE
        + '<a href="%s" rel="noopener">Web Arcade</a>' % ARCADE_SITE
        + "</nav>"
        + ECO_END
    )


def footer_html(nav_inner):
    return """<footer class="foot"><div class="wrap foot-in">
<div class="foot-brand"><img src="/favicon.svg" alt="" width="32" height="32"><div><p class="foot-name">%s</p><p class="foot-copy">&copy; 2026 %s. All rights reserved.</p></div></div>
<nav aria-label="Footer">%s</nav>
%s
%s
</div></footer>""" % (NAME, NAME, nav_inner, ecosystem_nav_html(), adsly_slot_html())


def cat_lovers_callout():
    return (
        '<aside class="cat-lovers" aria-label="For cat lovers">'
        '<div class="cat-lovers-copy">'
        '<p class="cat-lovers-k">For cat lovers</p>'
        '<p>Six little things we like for a cozy cat, from a better nap spot to a monthly box of toys.</p>'
        '</div>'
        '<a class="cat-lovers-link" href="%s">See the picks</a>'
        '</aside>'
    ) % COZY_PICKS_HREF


def _slug_from_filename(filename):
    stem = filename[:-3]
    m = re.match(r"\d{4}-\d{2}-\d{2}-(.+)$", stem)
    return m.group(1) if m else stem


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
            out.append('<ol class="steps">\n%s\n</ol>' % "\n".join(items))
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
    thead = "<tr>%s</tr>" % "".join('<th scope="col">%s</th>' % inline(c) for c in header)
    body = []
    for row in rows:
        cells = row + [""] * (len(header) - len(row))
        tds = []
        for n, c in enumerate(cells[: len(header)]):
            if n == 0:
                tds.append('<th scope="row">%s</th>' % inline(c))
            else:
                tds.append("<td>%s</td>" % inline(c))
        body.append("<tr>%s</tr>" % "".join(tds))
    return (
        '<div class="blog-table-wrap"><table class="blog-table"><thead>%s</thead><tbody>%s</tbody></table></div>'
        % (thead, "".join(body))
    ), i


def pretty_date(date_str):
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    return "%s %d, %d" % (dt.strftime("%B"), dt.day, dt.year)


def rfc822(date_str):
    dt = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return format_datetime(dt)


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
        "sameAs": [CLAPPY_SITE, TALLY_SITE, ARCADE_SITE],
    }


def game_node(app):
    node = {
        "@type": ["VideoGame", "SoftwareApplication"] if app["kind"] != "Focus planner" and app["kind"] != "Calorie counter" and app["kind"] != "Decision maker" else "SoftwareApplication",
        "@id": SITE + "/apps/%s/#app" % app["slug"],
        "name": app["name"],
        "url": SITE + "/apps/%s/" % app["slug"],
        "applicationCategory": "GameApplication" if "game" in app["kind"].lower() or app["kind"] in (
            "Block puzzle", "Cozy logic puzzle", "Cozy tidying puzzle", "Digging adventure",
            "Word duel", "Text adventure roguelike", "Rhythm game", "Teaching game",
        ) else "UtilitiesApplication",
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


def page_shell(title, desc, path, body, extra_head="", jsonld="", og_type="website", twitter_card="summary"):
    extra = ("\n" + extra_head) if extra_head else ""
    ld = ("\n" + jsonld) if jsonld else ""
    scripts = SPONSOR_SCRIPTS if "data-sponsor-slot" in body else ""
    ga = ga_head_html()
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
<meta name="theme-color" content="#f6f1e8">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="%(bn)s" href="%(site)s/blog/rss.xml">
<link rel="preload" href="/assets/fonts/newsreader.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css?v=%(v)s">%(x)s%(ld)s%(ga)s
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="head"><div class="wrap head-in">
<a class="brand" href="/" aria-label="%(n)s, home"><img src="/favicon.svg" alt="" width="36" height="36"><span><b>Minimal</b> Style Publishing</span></a>
<nav class="nav" aria-label="Main"><a href="/#apps">Apps</a><a href="/blog/">Blog</a><a href="/tools/">Tools</a><a href="/privacy/">Privacy</a><a href="/contact/">Contact</a></nav>
</div></header>
<main id="main">
%(b)s</main>
%(foot)s
%(scripts)s</body>
</html>
""" % {
        "t": esc(title), "d": esc(desc), "u": SITE + path, "n": NAME, "v": CSS_V,
        "b": body, "e": EMAIL, "x": extra, "ld": ld, "og": og_type, "tw": twitter_card,
        "bn": esc(BLOG_NAME, quote=True), "site": SITE, "ga": ga, "scripts": scripts,
        "foot": footer_html(studio_footer_nav()),
    }


def extra_head_article(post):
    bits = [
        '<meta property="article:published_time" content="%s">' % post["date"],
        '<meta property="article:modified_time" content="%s">' % post["updated"],
        '<meta property="article:author" content="%s">' % esc(NAME, quote=True),
    ]
    if post.get("image"):
        img = post["image"] if post["image"].startswith("http") else SITE + post["image"]
        bits.append('<meta property="og:image" content="%s">' % esc(img, quote=True))
        bits.append('<meta property="og:image:alt" content="%s">' % esc(post["image_alt"], quote=True))
        bits.append('<meta name="twitter:image" content="%s">' % esc(img, quote=True))
    return "\n".join(bits)


def index_body(posts):
    cards = []
    for p in posts:
        shot = ""
        if p.get("image"):
            shot = (
                '<a class="blog-card-shot" href="%s" tabindex="-1" aria-hidden="true">'
                '<img src="%s" alt="" width="660" height="1430" loading="lazy"></a>'
                % (p["path"], esc(p["image"], quote=True))
            )
        cards.append(
            """<li class="blog-card">
<div class="blog-card-body">
<p class="blog-card-meta"><time datetime="%s">%s</time></p>
<h2><a href="%s">%s</a></h2>
<p>%s</p>
<p class="blog-card-more"><a href="%s">Read the article</a></p>
</div>
%s
</li>"""
            % (p["date"], pretty_date(p["date"]), p["path"], esc(p["title"]), esc(p["description"]), p["path"], shot)
        )
    listing = '<ol class="blog-list">\n%s\n</ol>' % "\n".join(cards) if cards else "<p>The first articles are on the way.</p>"
    return """<section class="page-hero"><div class="wrap">
<p class="eyebrow">Journal</p>
<h1>Blog</h1>
<p class="lead">How our iPhone games and apps play, what is live on the App Store, and what is coming soon. Facts on this blog come from the pages on this site.</p>
<p class="blog-rss"><a href="/blog/rss.xml">RSS feed</a></p>
</div></section>
<section class="blog-index"><div class="wrap">
%s
%s
</div></section>
""" % (listing, sponsor_aside_html())


def index_jsonld(posts):
    blog_posts = [{
        "@type": "BlogPosting",
        "headline": p["title"],
        "url": p["url"],
        "datePublished": p["date"],
        "description": p["description"],
    } for p in posts]
    graph = [
        org_node(),
        {
            "@type": "WebSite",
            "@id": SITE + "/#website",
            "name": NAME,
            "url": SITE + "/",
            "publisher": {"@id": SITE + "/#organization"},
        },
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
    ]
    return json_ld({"@context": "https://schema.org", "@graph": graph})


def article_body(post):
    known = apps_by_slug()
    related = []
    for slug in post["games"]:
        app = known[slug]
        privacy = app_privacy_url(app)
        support = app_support_url(app)
        priv_rel = ' rel="noopener"' if privacy.startswith("http") else ""
        supp_rel = ' rel="noopener"' if support.startswith("http") else ""
        related.append(
            '<li><a href="/apps/%s/">%s</a> · <a href="%s"%s>Privacy</a> · <a href="%s"%s>Support</a></li>'
            % (slug, esc(app["name"]), esc(privacy, quote=True), priv_rel, esc(support, quote=True), supp_rel)
        )
    related_html = ""
    if related:
        related_html = (
            '<aside class="blog-related" aria-labelledby="related-games">'
            '<h2 id="related-games">Game and app pages</h2><ul>%s</ul></aside>' % "".join(related)
        )
    cat_html = cat_lovers_callout() if post.get("cat_picks") else ""
    faq_html = ""
    if post["faq"]:
        items = []
        for item in post["faq"]:
            items.append('<div class="blog-faq-item"><h3>%s</h3><p>%s</p></div>' % (esc(item["q"]), inline(item["a"])))
        faq_html = '<section class="blog-faq" aria-labelledby="faq-heading"><h2 id="faq-heading">FAQ</h2>%s</section>' % "".join(items)
    figure = ""
    if post.get("image"):
        figure = (
            '<figure class="blog-hero-shot"><img src="%s" alt="%s" width="660" height="1430"></figure>'
            % (esc(post["image"], quote=True), esc(post["image_alt"], quote=True))
        )
    return """<article class="blog-article">
<header class="page-hero blog-article-hero"><div class="wrap blog-article-grid">
<div>
<p class="crumb"><a href="/blog/">&larr; Blog</a></p>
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
<div class="blog-body"><div class="wrap">
<div class="prose blog-prose">
%(body)s
%(faq)s
%(cat)s
%(related)s
<p class="blog-source">Facts in this article come from the Minimal Style Publishing pages. Questions: <a href="mailto:%(email)s">%(email)s</a>.</p>
</div>
%(slot)s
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
        "cat": cat_html,
        "related": related_html,
        "email": EMAIL,
        "slot": sponsor_aside_html(),
    }


def article_jsonld(post):
    known = apps_by_slug()
    about = [game_node(known[slug]) for slug in post["games"]]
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
        "mentions": [{"@id": node["@id"]} for node in about],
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
        graph.append({
            "@type": "FAQPage",
            "@id": post["url"] + "#faq",
            "mainEntity": [{
                "@type": "Question",
                "name": item["q"],
                "acceptedAnswer": {"@type": "Answer", "text": _plain(item["a"])},
            } for item in post["faq"]],
        })
    return json_ld({"@context": "https://schema.org", "@graph": graph})


def _plain(text):
    text = _LINK.sub(r"\1", text)
    return text.replace("**", "").replace("*", "").replace("`", "")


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
            % {"title": xml_esc(p["title"]), "url": xml_esc(p["url"]), "pub": rfc822(p["date"]), "desc": xml_esc(p["description"])}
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
""" % {"name": xml_esc(BLOG_NAME), "site": SITE, "desc": xml_esc(BLOG_DESC), "last": last, "items": "\n".join(items)}


def llms_txt(posts):
    lines = [
        "# %s" % NAME,
        "",
        "> %s is a small independent studio making simple, polished games and apps for iPhone. Site: %s/" % (NAME, SITE),
        "",
        "The studio site lists each game and app, whether it is live on the App Store or coming soon, and links to privacy and support pages. Sponsor cards on the home page and blog are ordinary links. Google Analytics loads only when a GA4 measurement ID is configured; with that ID empty, the site does not send visitor data to Google.",
        "",
        "## Games and apps",
        "",
    ]
    for a in APPS:
        status = "Live on the App Store" if a["status"] == "live" else "Coming soon"
        extra = " App Store: %s" % a["store_url"] if a.get("store_url") else ""
        lines.append("- [%s](%s/apps/%s/): %s Status: %s.%s" % (a["name"], SITE, a["slug"], a["tagline"], status, extra))
        if a.get("site"):
            lines.append("  - Official site: %s" % a["site"])
        privacy = app_privacy_url(a)
        support = app_support_url(a)
        if privacy.startswith("http") or os.path.exists(os.path.join(_repo_root(), privacy.lstrip("/"), "index.html")):
            lines.append("  - Privacy: %s" % abs_or_site(privacy))
        if support.startswith("http") or os.path.exists(os.path.join(_repo_root(), support.lstrip("/"), "index.html")):
            lines.append("  - Support: %s" % abs_or_site(support))
    lines += [
        "",
        "## Free tools",
        "",
        "- [Tools index](%s/tools/)" % SITE,
        "- [Word Duel helper](%s/tools/word-duel-helper/): 5-letter Wordle / Word Duel pattern and letter helper" % SITE,
        "- [Cozy puzzle finder](%s/tools/cozy-puzzle-finder/): 4-question quiz recommending Nappy Cat, Phi Bloom, Clappy Cat, or Winnow" % SITE,
        "- [Single-task focus timer](%s/tools/single-task-timer/): Pomodoro and custom timer with a sound toggle" % SITE,
        "",
        "## Planners",
        "",
        "- [Payday: Paycheck Budget Planner](%s/planners/paycheck-budget-planner/): offline desktop planner with a bill tracker and purchase calculator, for US dollars. Digital download for $9.99 on Etsy: https://www.etsy.com/listing/4652815080/paycheck-budget-planner-with-bill" % SITE,
        "",
        "## Blog",
        "",
        "- [Blog index](%s/blog/)" % SITE,
        "- [RSS](%s/blog/rss.xml)" % SITE,
    ]
    for p in posts:
        lines.append("- [%s](%s): %s" % (p["title"], p["url"], p["description"]))
    lines += [
        "",
        "## Studio",
        "",
        "- [Home](%s/)" % SITE,
        "- [Tools](%s/tools/)" % SITE,
        "- [Privacy](%s/privacy/)" % SITE,
        "- [Advertise](%s/advertise/)" % SITE,
        "- [Copyright](%s/copyright/)" % SITE,
        "- [Contact](%s/contact/)" % SITE,
        "- [Cozy cat picks](%s/cozy-cat-picks/): a short list of cozy cat things. Some links on that page are affiliate links." % SITE,
        "- [Books](%s/books/): Sewing Machine SOS from The Sewing Haven, a 66-page PDF for sewing-machine problems. $19. Buying is at https://sos.sewinghaven.com/" % SITE,
        "- [Sewing Machine SOS](%s/books/sewing-machine-sos/): 63 problems, one to a page. Tap the stitch that looks like yours to see where it starts and the first thing to try. SewPilot, the iPhone app that goes with the book, is coming soon." % SITE,
        "- [The Sewing Haven](%s/books/sewing-haven/): plain-language books about sewing machines." % SITE,
        "- [After Dessert](%s/date): the page the squares in the After Dessert book open." % SITE,
        "- [The Quilt Coloring Studio](%s/quilts/): the page the QR codes in The Quilt Coloring Studio book open." % SITE,
        "- [Clappy Cat](%s): official Clappy Cat site" % CLAPPY_SITE,
        "- [Tally for Cal'ies](%s): dedicated Tally for Cal'ies site. Coming soon on the App Store." % TALLY_SITE,
        "- [MSP Web Arcade](%s): browser games from Minimal Style Publishing" % ARCADE_SITE,
        "- Email: %s" % EMAIL,
        "- [Sitemap](%s/sitemap.xml)" % SITE,
        "",
    ]
    return "\n".join(lines)


def robots_txt():
    agents = ["*", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "anthropic-ai", "PerplexityBot", "Google-Extended", "Applebot-Extended"]
    blocks = ["User-agent: %s\nAllow: /" % agent for agent in agents]
    return (
        "\n\n".join(blocks)
        + "\n\nSitemap: %s/sitemap.xml\n" % SITE
        + "# LLM-oriented site summary: %s/llms.txt\n" % SITE
    )


def home_blog_html(posts):
    if not posts:
        return ""
    items = []
    for p in posts[:3]:
        items.append(
            '<li><p class="blog-card-meta"><time datetime="%s">%s</time></p>'
            '<h3><a href="%s">%s</a></h3><p>%s</p></li>'
            % (p["date"], pretty_date(p["date"]), p["path"], esc(p["title"]), esc(p["description"]))
        )
    return """<section class="home-blog"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Journal</p><h2>From the blog</h2></div>
<p class="count"><a href="/blog/">All articles</a></p></div>
<ul class="home-blog-list">
%s
</ul>
</div></section>
""" % "\n".join(items)
