#!/usr/bin/env python3
"""Product families and shopper categories for the Etsy shop.

tools/shop_families.json holds:
  categories          shopper-oriented categories ({slug, name, description})
  families            {family_key: {name, categories: [...], kind?: "series"}}
  listings            explicit overrides {etsy_id: {family, edition?}}
  category_redirects  old category URLs -> new URLs
  category_rules      [[category, regex], ...] used for new families

Each product in tools/shop_data.json carries "family" (and optionally
"edition"). assign_families() fills those in:
  1. an explicit override in "listings" wins;
  2. otherwise an existing "family" on the product is kept;
  3. otherwise the listing joins the family whose listings have the most
     similar titles (same leading title segment, or high token overlap);
  4. otherwise it starts a new family, whose categories come from the rules.
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAMILIES = ROOT / "tools" / "shop_families.json"

EDITION_WORDS = {
    "standard", "deluxe", "interactive", "collection", "license", "licence", "bundle",
    "edition", "premium", "basic", "plus", "complete", "expanded",
}
STOP = EDITION_WORDS | {
    "the", "a", "an", "and", "for", "with", "of", "to", "in", "on", "or", "by", "from",
    "printable", "digital", "download", "pdf", "pdfs", "mac", "windows", "app",
}
GENERIC = {"kid", "kids", "family", "game", "games", "book", "planner", "activity", "activities"}


def load_config():
    return json.loads(FAMILIES.read_text(encoding="utf-8"))


def save_config(config):
    text = json.dumps(config, ensure_ascii=False, indent=2) + "\n"
    if not FAMILIES.exists() or FAMILIES.read_text(encoding="utf-8") != text:
        FAMILIES.write_text(text, encoding="utf-8")


def slugify(text):
    text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def segments(title):
    return [s.strip() for s in str(title).split(",") if s.strip()]


def strip_edition(text):
    words = text.split()
    while words and words[0].lower().strip(":") in EDITION_WORDS:
        words = words[1:]
    return " ".join(words)


def lead(title):
    """Leading title segment without edition words, lowercased."""
    segs = segments(title)
    first = strip_edition(segs[0]) if segs else str(title)
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", first.lower())).strip()


def tokens(title):
    text = unicodedata.normalize("NFKD", str(title)).encode("ascii", "ignore").decode("ascii").lower()
    return {w for w in re.findall(r"[a-z]+", text) if w not in STOP and not re.fullmatch(r"\d+", w)}


def stem(word):
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def core_tokens(title):
    """Stemmed, significant tokens of the whole title."""
    text = unicodedata.normalize("NFKD", str(title)).encode("ascii", "ignore").decode("ascii").lower()
    out = set()
    for w in re.findall(r"[a-z]+", text):
        if w in STOP or w in {"printable", "fillable"}:
            continue
        out.add(stem(w))
    return out


def lead_tokens(title):
    return [stem(w) for w in lead(title).split() if w not in STOP and w not in {"printable", "fillable"}]


def similarity(a, b):
    """0..1 score for two listing titles."""
    la, lb = lead(a), lead(b)
    if la and la == lb:
        return 1.0
    # Shared leading words: "Kids Restaurant Activity Sheets" vs "Kids Restaurant Activity Bundle".
    pa, pb = lead_tokens(a), lead_tokens(b)
    prefix = 0
    for x, y in zip(pa, pb):
        if x != y:
            break
        prefix += 1
    if prefix >= 2 and len(set(pa[:prefix]) - GENERIC) >= 1:
        return 0.9
    la_set, lb_set = set(pa), set(pb)
    if la_set and lb_set:
        lead_shared = la_set & lb_set
        smaller = la_set if len(la_set) <= len(lb_set) else lb_set
        if len(lead_shared) >= 2 and lead_shared - GENERIC and smaller <= (la_set | lb_set) and lead_shared == smaller:
            return 0.8
    ta, tb = core_tokens(a), core_tokens(b)
    if not ta or not tb:
        return 0.0
    shared = ta & tb
    meaningful = shared - GENERIC
    jacc = len(shared) / len(ta | tb)
    contain = len(shared) / min(len(ta), len(tb))
    # Most of the shorter title's words appear in the other, including a distinctive one.
    if contain >= 0.6 and len(meaningful) >= 1 and len(shared) >= 2:
        return max(0.75, jacc)
    if len(meaningful) < 2:
        return 0.0
    return max(jacc, contain * 0.8)


THRESHOLD = 0.6


def edition_label(title, family_name=""):
    """Guess an edition name from the listing title."""
    segs = segments(title)
    for seg in segs[1:]:
        low = seg.lower()
        if any(re.search(r"\b%s\b" % w, low) for w in EDITION_WORDS) or re.search(r"\b\d+ (?:game|adventures?|days?)\b", low):
            return seg
    first = segs[0] if segs else str(title)
    m = re.match(r"^(%s)\b" % "|".join(sorted(EDITION_WORDS)), first, re.I)
    if m:
        rest = strip_edition(first)
        if family_name and rest.lower() != family_name.lower():
            return "%s: %s" % (m.group(1).capitalize(), rest)
        return m.group(1).capitalize()
    if family_name and lead(title) != lead(family_name) and len(segs) > 1:
        return segs[1]
    return first


def categories_for(product, config):
    text = " ".join([product.get("title", ""), product.get("summary", "")])
    found = []
    for cat, pattern in config.get("category_rules", []):
        if re.search(pattern, text, re.I) and cat not in found:
            found.append(cat)
    known = {c["slug"] for c in config["categories"]}
    found = [c for c in found if c in known]
    if not found:
        found = [config["categories"][-1]["slug"]]
    return found[:3]


def assign_families(data, config=None, persist=False):
    """Set product['family'] (and 'edition' when missing). Returns True if config grew."""
    config = config or load_config()
    overrides = config.get("listings", {})
    families = config.setdefault("families", {})
    products = data["products"]
    grew = False

    for p in products:
        o = overrides.get(p["etsy_id"])
        if o and o.get("family"):
            p["family"] = o["family"]
            if o.get("edition"):
                p["edition"] = o["edition"]

    def members(key):
        return [q for q in products if q.get("family") == key]

    for p in products:
        if p.get("family"):
            continue
        best, score = None, 0.0
        keys = list(families) + [q["family"] for q in products if q.get("family") and q["family"] not in families]
        for key in dict.fromkeys(keys):
            for q in members(key):
                if q is p:
                    continue
                s = similarity(p["title"], q["title"])
                if p.get("summary") and p.get("summary") == q.get("summary") and len(tokens(p["title"]) & tokens(q["title"])) >= 1:
                    s = max(s, 0.95)
                if s > score:
                    best, score = key, s
        if best and score >= THRESHOLD:
            p["family"] = best
        else:
            name = strip_edition(segments(p["title"])[0]) if segments(p["title"]) else p["title"]
            base = slugify(name) or "product-" + p["etsy_id"]
            key, n = base, 2
            taken = set(families) | {q.get("family") for q in products}
            while key in taken:
                key = "%s-%d" % (base, n)
                n += 1
            p["family"] = key
        if p["family"] not in families:
            group = [p]
            families[p["family"]] = {"name": strip_edition(segments(p["title"])[0]),
                                     "categories": categories_for(p, config)}
            grew = True

    # Edition labels for multi-listing families.
    for p in products:
        group = [q for q in members(p["family"]) if q.get("active", True)]
        if len(group) > 1 and not p.get("edition"):
            p["edition"] = edition_label(p["title"], families.get(p["family"], {}).get("name", ""))
    if persist and grew:
        save_config(config)
    return grew
