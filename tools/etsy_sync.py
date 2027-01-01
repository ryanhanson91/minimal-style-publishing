#!/usr/bin/env python3
"""Sync the active MinStylePub Etsy listings into the website shop.

Usage:
  python3 tools/etsy_sync.py && python3 tools/shop.py --check
  python3 tools/etsy_sync.py --dry-run   # show the resulting data; write nothing

Requires the environment variables ETSY_KEYSTRING and ETSY_SHARED_SECRET
(Etsy Open API v3 app key) and Pillow for downloading images.

Fetches every page of active listings from shop 69943418, adds new listings,
updates changed ones and sets listings that are no longer active to
"active": false (their pages redirect to /shop/). Descriptions are taken only
from the listing text, with contact details removed. Existing slugs and
categories stay stable; change a category by hand in tools/shop_data.json and
later syncs will keep it. Every listing image is stored. Listings are grouped
into product families: tools/shop_families.json can pin a listing to a family
and name its edition; otherwise a new listing joins the family with the most
similar titles, or starts a new family in categories chosen by keyword rules.
New families are added to tools/shop_families.json. Images are downloaded into memory and saved only as
resized copies. Nothing is written if the API returns an incomplete result.
This script does not commit or push.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlencode, urlsplit, unquote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import shop

SHOP_ID = "69943418"
API = "https://api.etsy.com/v3/application"
LIMIT = 100
VERSION = 1

EMAIL = re.compile(r"[\w.+%-]+\s*(?:@|\[at\]|\(at\))\s*[\w-]+(?:\s*(?:\.|\[dot\]|\(dot\))\s*[\w-]+)+", re.I)
PHONE = re.compile(
    r"(?<![\w$])(?:"
    r"(?:\+?1[\s.-]*)?(?:\(\d{3}\)|\d{3})[\s.-]*\d{3}[\s.-]*\d{4}"
    r"|\+\d[\d\s().-]{7,}\d"
    r")(?!\w)"
)
ADDRESS = re.compile(
    r"\b\d{1,6}\s+(?:[A-Za-z0-9.'-]+\s+){1,4}"
    r"(?:Street|St\.?|Avenue|Ave\.?|Road|Rd\.?|Boulevard|Blvd\.?|Lane|Ln\.?|Drive|Dr\.?|Court|Ct\.?|Terrace|Highway|Hwy\.?|Parkway)(?=\W|$)"
    r"|\bP\.?\s*O\.?\s*Box\s+\d+",
    re.I,
)
PERSONAL = re.compile(r"livingstyleminimum|apps\.apple\.com|play\.google\.com|minimalstylepublishing\.com/apps", re.I)


def has_contact(text):
    return bool(EMAIL.search(text) or PHONE.search(text) or ADDRESS.search(text) or PERSONAL.search(text))


def split_sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“'(])", text.strip()) if s.strip()]


def sanitize(text):
    text = html.unescape(html.unescape(str(text or "")))
    return unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n")


def clean_inline(text):
    text = re.sub(r"\s+", " ", sanitize(text)).strip()
    return " ".join(s for s in split_sentences(text) if not has_contact(s))


def listing_paragraphs(description):
    result = []
    pattern = re.compile(r"^(?:[•*\-–—]|\d+[.)])\s+")
    for block in re.split(r"\n\s*\n", sanitize(description)):
        parts = []  # (text, is bullet)
        for line in block.split("\n"):
            line = line.strip()
            if not line:
                continue
            bullet = bool(pattern.match(line))
            line = re.sub(r"^[•*\-–—]\s+", "", line)
            line = clean_inline(line)
            if line:
                parts.append([line, bullet])
        if not parts:
            continue
        for i in range(len(parts) - 1):
            line, bullet = parts[i]
            if bullet or parts[i + 1][1] or not re.search(r"[.!?:;]$", line):
                if not re.search(r"[.!?:;]$", line):
                    if parts[i + 1][1] and bullet:
                        parts[i][0] = line + ";"
                    elif parts[i + 1][1]:
                        parts[i][0] = line + ":"
                    else:
                        parts[i][0] = line + "."
        if len(parts) > 1 and not re.search(r"[.!?]$", parts[-1][0]):
            parts[-1][0] += "."
        result.append(" ".join(x[0] for x in parts))
    return result


def short_summary(paragraphs):
    # Use the listing's own sentences.
    first = paragraphs[0]
    chosen = []
    candidates = split_sentences(first)
    if len(first) < 260 and len(paragraphs) > 1:
        candidates += split_sentences(paragraphs[1])
    for s in candidates:
        if chosen and len(" ".join(chosen + [s])) > 300:
            break
        chosen.append(s)
        if len(" ".join(chosen)) >= 160:
            break
    summary = " ".join(chosen)
    if len(summary) > 420:
        summary = summary[:417].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"
    return summary


def concise_description(paragraphs):
    """Keep complete listing paragraphs, trimming very long descriptions."""
    if sum(len(p) for p in paragraphs) <= 2200:
        return paragraphs
    out, size = [], 0
    for p in paragraphs:
        if size + len(p) <= 1750:
            out.append(p)
            size += len(p)
        elif not out:
            part = []
            for s in split_sentences(p):
                if part and len(" ".join(part + [s])) > 1750:
                    break
                part.append(s)
            out.append(" ".join(part))
            size = len(out[0])
    # Preserve closing download, usage and disclosure information.
    last = paragraphs[-1]
    if last not in out and len(last) <= 450:
        out.append(last)
    return out


def contains(pattern, text):
    return re.search(pattern, text, re.I) is not None


def classify(title, tags, available):
    def by_text(t):
        t = t.lower()
        rules = [
            ("templates", r"\bspreadsheets?\b|\bexcel\b|\bxlsx\b|google sheets"),
            ("games", r"murder mystery|party game|dinner party game|escape room"),
            ("printables", r"road[ -]trip|valentine|\bbinders?\b"),
            ("planners", r"\bplanners?\b|\bdaycare\b|child care|budget planner"),
            ("printables", r"activity (?:book|bundle|sheet|pack)|valentine"),
            ("coloring", r"\bcolou?ring\b"),
            ("printables", r"devotional|\bjournals?\b|stickers?|\bworksheets?\b|\bposters?\b"),
            ("games", r"\bgames?\b|\bbingo\b|puzzles?|trivia"),
            ("templates", r"\btemplates?\b|invoice|tracker|receipts?"),
            ("planners", r"\borganizers?\b|\bbudget\b|generator|calendar|checklist"),
            ("printables", r"printable|\bcards?\b|\bpdf\b"),
        ]
        for cat, pattern in rules:
            if contains(pattern, t):
                if cat == "coloring" and cat not in available:
                    cat = "printables"
                if cat in available:
                    return cat
        return None

    found = by_text(title)
    if found:
        return found
    for tag in tags or []:
        found = by_text(str(tag))
        if found:
            return found
    for fallback in ("printables", "templates"):
        if fallback in available:
            return fallback
    return sorted(available)[0]


class Api:
    def __init__(self):
        key = os.environ.get("ETSY_KEYSTRING", "").strip()
        secret = os.environ.get("ETSY_SHARED_SECRET", "").strip()
        missing = [n for n, v in (("ETSY_KEYSTRING", key), ("ETSY_SHARED_SECRET", secret)) if not v]
        if missing:
            raise SystemExit("Missing environment variable(s): " + ", ".join(missing))
        self.headers = {"x-api-key": key + ":" + secret, "Accept": "application/json",
                        "User-Agent": "MinimalStylePublishing-ShopSync/1.0"}

    def get(self, path, **params):
        url = API + path + ("?" + urlencode(params) if params else "")
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers=self.headers)
                with urllib.request.urlopen(req, timeout=60) as response:
                    return json.load(response)
            except urllib.error.HTTPError as e:
                if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                    retry = e.headers.get("Retry-After", "")
                    time.sleep(min(int(retry), 30) if retry.isdigit() else 2 ** (attempt + 1))
                    continue
                raise SystemExit("Etsy API error: HTTP %d for %s" % (e.code, path))
            except (urllib.error.URLError, TimeoutError) as e:
                if attempt < 3:
                    time.sleep(2 ** (attempt + 1))
                    continue
                raise SystemExit("Etsy API request failed for %s: %s" % (path, type(e).__name__))
        raise SystemExit("Etsy API request failed for " + path)


def fetch_listings(api):
    listings, offset = {}, 0
    while True:
        data = api.get("/shops/%s/listings/active" % SHOP_ID, limit=LIMIT, offset=offset, includes="Images")
        if not isinstance(data, dict) or not isinstance(data.get("results"), list) or not isinstance(data.get("count"), int):
            raise SystemExit("Unexpected Etsy listings response; nothing was changed.")
        results = data["results"]
        total = data["count"]
        for item in results:
            pid = str(item["listing_id"])
            if pid in listings:
                raise SystemExit("Etsy listings changed during pagination; rerun the sync. Nothing was changed.")
            listings[pid] = item
        offset += len(results)
        if offset >= total:
            break
        if not results:
            raise SystemExit("Etsy returned an incomplete list; nothing was changed.")

    active = {}
    for pid, item in listings.items():
        if str(item.get("shop_id", SHOP_ID)) != SHOP_ID:
            raise SystemExit("Etsy returned a listing from another shop; nothing was changed.")
        if item.get("state", "active") == "active" and not item.get("is_private"):
            active[pid] = item

    missing = [pid for pid, item in active.items() if not item.get("images")]
    for start in range(0, len(missing), 50):
        chunk = missing[start:start + 50]
        data = api.get("/listings/batch", listing_ids=",".join(chunk), includes="Images")
        for item in data.get("results", []):
            pid = str(item.get("listing_id"))
            if pid in active and item.get("images"):
                active[pid]["images"] = item["images"]
    for pid, item in active.items():
        if not item.get("images"):
            data = api.get("/listings/%s/images" % pid)
            item["images"] = data.get("results", [])
    return active


def slugify(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def canonical_url(listing):
    pid = str(listing["listing_id"])
    parts = [p for p in urlsplit(listing.get("url") or "").path.split("/") if p]
    slug = ""
    if "listing" in parts:
        i = parts.index("listing")
        if i + 2 < len(parts) and parts[i + 1] == pid:
            slug = unquote(parts[i + 2])
    slug = slugify(slug)
    return "https://www.etsy.com/listing/%s%s" % (pid, "/" + slug if slug else ""), slug


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:20]


def make_entry(listing, old, data, used_slugs):
    pid = str(listing["listing_id"])
    title = clean_inline(listing["title"])
    paragraphs = listing_paragraphs(listing.get("description", ""))
    if not title or not paragraphs:
        raise ValueError("listing has no usable title or description")
    url, url_slug = canonical_url(listing)
    images = sorted(listing.get("images") or [], key=lambda im: im.get("rank", 0))
    image_entries = []
    name = title.split(",")[0].strip() or title
    for im in images:
        source = im.get("url_fullxfull") or im.get("url_570xN")
        if not source:
            continue
        u = urlsplit(source)
        if u.scheme != "https" or not ((u.hostname or "") == "etsystatic.com" or (u.hostname or "").endswith(".etsystatic.com")):
            continue
        alt = clean_inline(im.get("alt_text") or "")
        if not alt:
            alt = name if not image_entries else "%s, image %d" % (name, len(image_entries) + 1)
        image_entries.append({"source": source, "alt": alt})
    if not image_entries:
        raise ValueError("listing has no usable images")

    price = listing["price"]
    amount = Decimal(str(price["amount"])) / Decimal(str(price["divisor"]))
    description = concise_description(paragraphs)
    content_hash = digest({"v": VERSION, "description": paragraphs})
    title_hash = digest(title)

    entry = {
        "etsy_id": pid,
        "active": True,
        "title": title,
        "url": url,
        "price": format(amount, ".2f"),
        "currency": price["currency_code"],
        "images": image_entries,
        "format": {"download": "Digital download", "physical": "Physical item", "both": "Physical and digital item"}.get(listing.get("listing_type"), ""),
        "etsy_content_hash": content_hash,
        "etsy_title_hash": title_hash,
    }
    if not old or not old.get("name") or (old.get("title") != title):
        entry["name"] = name
    if not old or old.get("etsy_content_hash") != content_hash:
        entry.update({
            "summary": short_summary(paragraphs),
            "description": description[1:] if len(description) > 1 else description,
            "included": [],
            "steps": [],
            "facts": [],
        })
        # Show the complete concise description on the product page.
        entry["description"] = description
        # Preserve the short summary of a pre-existing listing on first sync
        # when that summary is still usable.
        if old and not old.get("etsy_content_hash") and old.get("summary") and not has_contact(old["summary"]):
            if pid == "4652815080":
                entry["summary"] = old["summary"]
    if not old:
        base = slugify(name) or url_slug or "product-" + pid
        if len(base) > 80:
            base = base[:81].rsplit("-", 1)[0]
        slug = base
        if slug in used_slugs:
            slug = base + "-" + pid
        entry["slug"] = slug
        entry["category"] = classify(title, listing.get("tags"), {c["slug"] for c in data["categories"]})
    return entry


def cleanup_images(data):
    """Remove superseded copies created by tools/shop.py."""
    keep = set()
    for p in shop.active(data):
        for i in range(len(p["images"])):
            keep.add((ROOT / shop.image_paths(p, i).lstrip("/")).resolve())
        keep.add((ROOT / shop.preview_path(p).lstrip("/")).resolve())
    root = ROOT / "assets" / "shop"
    if not root.exists():
        return
    for path in root.glob("*/*"):
        if path.is_file() and re.fullmatch(r"\d{2}-[0-9a-f]{10}\.(?:webp|jpg)", path.name) and path.resolve() not in keep:
            path.unlink()
    for directory in root.iterdir():
        if directory.is_dir() and not any(directory.iterdir()):
            directory.rmdir()


def main():
    parser = argparse.ArgumentParser(description="Sync active Etsy listings and rebuild the shop.")
    parser.add_argument("--dry-run", action="store_true", help="print resulting shop data without writing")
    parser.add_argument("--allow-empty", action="store_true", help="allow deactivating every product if Etsy returns no active listings")
    args = parser.parse_args()

    listings = fetch_listings(Api())
    data = shop.load()
    if not listings and shop.active(data) and not args.allow_empty:
        raise SystemExit("Etsy returned no active listings; nothing was changed. Use --allow-empty to deactivate all products.")
    existing = {p["etsy_id"]: p for p in data["products"]}
    used = {p["slug"] for p in data["products"]}
    # Oldest listings first, after any existing products.
    ordered = sorted(listings.values(), key=lambda l: (l.get("original_creation_timestamp") or l.get("created_timestamp") or 0, int(l["listing_id"])))
    entries, skipped = [], []
    added = changed = 0
    for listing in ordered:
        pid = str(listing["listing_id"])
        old = existing.get(pid)
        try:
            entry = make_entry(listing, old, data, used)
        except ValueError as e:
            skipped.append(pid)
            print("Skipped listing %s: %s" % (pid, e), file=sys.stderr)
            continue
        used.add(old["slug"] if old else entry["slug"])
        if old is None:
            added += 1
            entries.append(entry)
        elif any(old.get(k) != v for k, v in entry.items()):
            changed += 1
            entries.append(entry)
    # A returning listing gets its original page back instead of a redirect.
    by_id = {p["etsy_id"]: p for p in data["products"]}
    for entry in entries:
        p = by_id.get(entry["etsy_id"])
        if p and not p.get("active", True) and shop.product_path(p) in p.get("redirects", []):
            p["redirects"].remove(shop.product_path(p))
    shop.upsert(data, entries)
    removed = 0
    for p in data["products"]:
        if p["etsy_id"] not in listings and p.get("active", True):
            p["active"] = False
            path = shop.product_path(p)
            if path not in p.setdefault("redirects", []):
                p["redirects"].append(path)
            removed += 1
        elif p["etsy_id"] in listings and p.get("active", True):
            # A returning listing reactivates its original page.
            if shop.product_path(p) in p.get("redirects", []):
                p["redirects"].remove(shop.product_path(p))
    # Group listings into product families (overrides in tools/shop_families.json
    # win; otherwise title/summary similarity decides) and remember the result.
    import shop_family
    config = shop_family.load_config()
    shop_family.assign_families(data, config)
    shop.validate(data)
    if args.dry_run:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        shop.download_images(data)
        shop.save_data(data)
        shop_family.save_config(config)
        subprocess.run([sys.executable, str(ROOT / "tools" / "shop.py")], cwd=str(ROOT), check=True)
        cleanup_images(data)
    print("Etsy sync: %d active listings, %d added, %d updated, %d deactivated, %d skipped."
          % (len(listings), added, changed, removed, len(skipped)), file=sys.stderr)


if __name__ == "__main__":
    main()
