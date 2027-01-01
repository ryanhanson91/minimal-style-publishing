"""Family, category and hub rendering for the reorganized Etsy shop.

Imported by tools/shop.py. All pages are generated from tools/shop_data.json
(one entry per Etsy listing) and tools/shop_families.json (families,
shopper categories, overrides).
"""
from __future__ import annotations

import json
import re
from decimal import Decimal
from pathlib import Path

import shop
import shop_family
import shop_images

ROOT = shop.ROOT
SITE = shop.SITE
esc = shop.esc


# ---------------------------------------------------------------- model

def prepare(data, persist=False):
    """Assign families and make sure every listing image is stored locally."""
    config = shop_family.load_config()
    shop_family.assign_families(data, config, persist=persist)
    return config


def legacy_path(p):
    return "/shop/%s/%s/" % (p["category"], p["slug"])


def family_groups(data, config):
    groups = {}
    order = []
    for p in shop.active(data):
        key = p["family"]
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(p)
    fams = []
    for key in order:
        meta = config.get("families", {}).get(key, {})
        members = sorted(groups[key], key=lambda p: (price_value(p), int(p["etsy_id"])))
        cats = [c for c in meta.get("categories", []) if any(c == x["slug"] for x in config["categories"])]
        if not cats:
            cats = shop_family.categories_for(members[0], config)
        name = meta.get("name") or shop.display_name(members[0])
        fams.append({
            "key": key,
            "name": name,
            "members": members,
            "categories": cats,
            "primary": cats[0],
            "kind": meta.get("kind", "editions"),
            "path": "/shop/%s/%s/" % (cats[0], key),
        })
    return fams


def price_value(p):
    try:
        return Decimal(str(p.get("price"))) if p.get("price") not in (None, "") else Decimal("Infinity")
    except Exception:
        return Decimal("Infinity")


def money(value):
    return "$" + "{:,.2f}".format(value)


def from_price(fam):
    prices = [price_value(p) for p in fam["members"] if price_value(p).is_finite()]
    if not prices:
        return ""
    lo, hi = min(prices), max(prices)
    if len(fam["members"]) > 1 and hi != lo:
        return "From " + money(lo)
    return money(lo)


def min_price(fam):
    prices = [price_value(p) for p in fam["members"] if price_value(p).is_finite()]
    return float(min(prices)) if prices else 0.0


def cat_by_slug(config, slug):
    return next(c for c in config["categories"] if c["slug"] == slug)


def used_categories(config, fams):
    used = {c for f in fams for c in f["categories"]}
    return [c for c in config["categories"] if c["slug"] in used]


def family_for_listing(fams):
    out = {}
    for f in fams:
        for p in f["members"]:
            out[p["etsy_id"]] = f
    return out


def newest_key(fam):
    return max(int(p["etsy_id"]) for p in fam["members"])


# ---------------------------------------------------------------- images

def local_images(p):
    return [ROOT / shop.image_paths(p, i).lstrip("/") for i in range(len(p["images"]))]


def family_image(fam, config, write=True):
    """Return dict(src, preview, alt, generated, width, height) for cards and hero."""
    members = [(p, local_images(p)) for p in fam["members"]]
    override = (config.get("images") or {}).get(fam["key"])
    choice = shop_images.choose(fam["key"], members, None, override)
    if choice is None:
        return None
    kind, payload = choice
    if kind == "real":
        c, s, _, p, i, path = payload
        src = shop.image_paths(p, i)
        return {"src": src, "preview": str(Path(src).with_suffix(".jpg")) if i == 0 else src,
                "alt": p["images"][i].get("alt") or fam["name"], "generated": False, "path": path}
    candidates = payload
    sources = shop_images.pick_sources(candidates)
    parts = [shop_images.VERSION, fam["name"], fam["primary"], [Path(c[5]).name for c in sources]]
    digest = shop_images._digest(parts)
    target = shop_images.OUT / ("%s-%s.webp" % (fam["key"], digest))
    if write and (not target.exists() or not target.with_suffix(".jpg").exists()):
        shop_images.render(target, fam["name"], fam["primary"], [c[5] for c in sources])
    src = "/assets/shop/families/%s" % target.name
    return {"src": src, "preview": str(Path(src).with_suffix(".jpg")),
            "alt": "%s, preview of the printable pages" % fam["name"], "generated": True,
            "path": target, "sources": [Path(c[5]).name for c in sources]}


def picture(info, priority=False, cls=""):
    path = info["path"]
    if path.exists():
        w, h = shop.webp_size(path)
    else:
        w, h = 1200, 960
    loading = 'fetchpriority="high"' if priority else 'loading="lazy" decoding="async"'
    return '<img src="%s" width="%d" height="%d" alt="%s" %s%s>' % (
        esc(info["src"]), w, h, esc(info["alt"]), loading, ' class="%s"' % cls if cls else "")


def cleanup_generated(keep):
    root = shop_images.OUT
    if not root.exists():
        return
    keep = {Path(k).name for k in keep}
    for path in root.iterdir():
        if path.is_file() and path.name not in keep and re.fullmatch(r"[a-z0-9-]+-[0-9a-f]{10}\.(?:webp|jpg)", path.name):
            path.unlink()


# ---------------------------------------------------------------- pieces

def cat_class(slug):
    return "cat-" + slug


def badges(fam):
    out = []
    price = from_price(fam)
    if price:
        out.append('<span class="shop-badge shop-badge-price">%s</span>' % esc(price))
    n = len(fam["members"])
    if n > 1:
        word = "options" if fam["kind"] == "series" else "editions"
        out.append('<span class="shop-badge shop-badge-editions">%d %s</span>' % (n, word))
    return '<div class="shop-badges">%s</div>' % "".join(out) if out else ""


def family_card(fam, config, images, hidden_ok=True):
    c = cat_by_slug(config, fam["primary"])
    info = images[fam["key"]]
    search = " ".join([fam["name"]] + [p["title"] for p in fam["members"]] + [p.get("summary", "") for p in fam["members"][:1]])
    n = len(fam["members"])
    cta = "See %d %s" % (n, "options" if fam["kind"] == "series" else "editions") if n > 1 else "View details"
    return """<article class="shop-card %(catcls)s" data-cats="%(cats)s" data-price="%(price).2f" data-new="%(new)d" data-search="%(search)s">
<a class="shop-card-image" href="%(path)s" tabindex="-1" aria-hidden="true">%(img)s%(badges)s</a>
<div class="shop-card-body"><p class="eyebrow">%(cat)s</p>
<h3><a href="%(path)s">%(name)s</a></h3>
<p>%(summary)s</p>
<p class="shop-card-more"><a href="%(path)s" aria-label="%(cta)s: %(name)s">%(cta)s <span aria-hidden="true">&rarr;</span></a></p>
</div></article>""" % dict(
        catcls=cat_class(fam["primary"]), cats=esc(" ".join(fam["categories"])), price=min_price(fam),
        new=newest_key(fam), search=esc(search.lower()), path=fam["path"], img=picture(info),
        badges=badges(fam), cat=esc(c["name"]), name=esc(fam["name"]),
        summary=esc(fam["members"][0]["summary"]), cta=esc(cta))


def grid(fams, config, images, attrs=""):
    return '<div class="shop-grid"%s>\n%s\n</div>' % (attrs, "\n".join(family_card(f, config, images) for f in fams))


def crumbs(items):
    return shop.breadcrumbs(items)


def category_chips(config, fams, current=None):
    links = []
    for c in used_categories(config, fams):
        n = sum(1 for f in fams if c["slug"] in f["categories"])
        cur = ' aria-current="page"' if c["slug"] == current else ""
        links.append('<a class="shop-chip %s" href="%s"%s>%s <span>%d</span></a>' % (
            cat_class(c["slug"]), shop.category_path(c), cur, esc(c["name"]), n))
    return '<nav class="shop-chips" aria-label="Shop categories">%s</nav>' % "".join(links)


# ---------------------------------------------------------------- pages

def hub(data, config, fams, images):
    cats = []
    for c in used_categories(config, fams):
        members = [f for f in fams if c["slug"] in f["categories"]]
        # Representative image: prefer a real colorful image, else the first family.
        rep = next((f for f in members if not images[f["key"]]["generated"]), members[0])
        n = len(members)
        cats.append("""<a class="shop-tile %(cls)s" href="%(href)s">
<span class="shop-tile-image">%(img)s</span>
<span class="shop-tile-body"><span class="shop-category-name">%(name)s</span><span class="shop-tile-desc">%(desc)s</span><small>%(count)s <span aria-hidden="true">&rarr;</span></small></span>
</a>""" % dict(cls=cat_class(c["slug"]), href=shop.category_path(c), img=picture(images[rep["key"]]),
               name=esc(c["name"]), desc=esc(c["description"]), count=shop.count_label(n)))
    listings = sum(len(f["members"]) for f in fams)
    newest = sorted(fams, key=newest_key, reverse=True)[:4]
    hero_imgs = []
    for f in sorted(fams, key=lambda f: (images[f["key"]]["generated"], -newest_key(f))):
        if f["primary"] not in [h["primary"] for h in hero_imgs]:
            hero_imgs.append(f)
        if len(hero_imgs) == 3:
            break
    collage = "".join('<span class="shop-hero-pic shop-hero-pic-%d">%s</span>' % (i + 1, picture(images[f["key"]], i == 0))
                      for i, f in enumerate(hero_imgs))
    desc = "Printable and digital goods from Minimal Style Publishing: games, wedding and kids' activities, coloring books, planners and organizers. Buy on Etsy."
    chips = []
    for c in used_categories(config, fams):
        n = sum(1 for f in fams if c["slug"] in f["categories"])
        chips.append('<button type="button" class="shop-chip %s" data-filter="%s" aria-pressed="false">%s <span>%d</span></button>' % (
            cat_class(c["slug"]), esc(c["slug"]), esc(c["name"]), n))
    body = """<section class="shop-hero"><div class="wrap shop-hero-in">
<div class="shop-hero-copy">
<p class="eyebrow">MinStylePub shop on Etsy</p>
<h1>The Shop</h1>
<p class="lead">Printable games, activity books, coloring books, planners and organizers from Minimal Style Publishing. Browse by category, compare editions side by side, and buy securely on Etsy.</p>
<p class="shop-hero-stats"><span><b>%(nf)d</b> products</span><span><b>%(nl)d</b> Etsy listings</span><span><b>%(nc)d</b> categories</span></p>
<p class="row"><a class="btn" href="#all-products">Browse all products</a><a class="btn ghost" href="%(etsy)s">Visit our Etsy shop</a></p>
</div>
<div class="shop-hero-art" aria-hidden="true">%(collage)s</div>
</div></section>
<section class="shop-band shop-cats"><div class="wrap">
<div class="shop-heading"><h2>Shop by category</h2><span class="shop-note">Pick what you're planning for</span></div>
<div class="shop-tiles">%(cats)s</div>
</div></section>
<section class="shop-band alt" id="new"><div class="wrap">
<div class="shop-heading"><h2>Newest in the shop</h2><a class="shop-note" href="#all-products">See all products &darr;</a></div>
%(newest)s
</div></section>
<section class="shop-band" id="all-products"><div class="wrap">
<div class="shop-heading"><h2>All products</h2><span class="shop-note" id="shop-count">%(count)s</span></div>
<form class="shop-tools" id="shop-tools" role="search" hidden>
<div class="shop-search"><label for="shop-q">Search the shop</label><input id="shop-q" type="search" placeholder="Search products, e.g. quilt, wedding, mystery" autocomplete="off"></div>
<div class="shop-sort"><label for="shop-sort">Sort by</label><select id="shop-sort"><option value="featured">Featured</option><option value="new">Newest</option><option value="low">Price: low to high</option><option value="high">Price: high to low</option><option value="name">Name: A to Z</option></select></div>
<div class="shop-chips" role="group" aria-label="Filter by category"><button type="button" class="shop-chip is-all" data-filter="" aria-pressed="true">All <span>%(nf)d</span></button>%(chips)s</div>
</form>
%(all)s
<p class="shop-empty" id="shop-empty" hidden>No products match. <button type="button" class="shop-linkbtn" id="shop-reset">Clear search and filters</button></p>
<p class="shop-visit"><a class="btn ghost" href="%(etsy)s">Visit MinStylePub on Etsy</a></p>
</div></section>
%(js)s""" % dict(nf=len(fams), nl=listings, nc=len(used_categories(config, fams)), etsy=shop.ETSY_SHOP,
                collage=collage, cats="\n".join(cats), newest=grid(newest, config, images, ' data-row="new"'),
                count=shop.count_label(len(fams)), chips="".join(chips), all=grid(fams, config, images, ' id="shop-all"'),
                js=HUB_JS)
    node = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Shop", "description": desc,
            "url": SITE + "/shop/",
            "mainEntity": {"@type": "ItemList", "numberOfItems": len(fams),
                           "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f["name"], "url": SITE + f["path"]}
                                               for i, f in enumerate(fams)]}}
    first = images[hero_imgs[0]["key"]] if hero_imgs else None
    preview = first["preview"] if first and (ROOT / first["preview"].lstrip("/")).exists() else None
    return shop.page("Shop", desc, "/shop/", body, node, preview)


HUB_JS = r"""<script>
(function(){
var form=document.getElementById('shop-tools'),grid=document.getElementById('shop-all');
if(!form||!grid)return;
form.hidden=false;
var q=document.getElementById('shop-q'),sort=document.getElementById('shop-sort'),count=document.getElementById('shop-count'),empty=document.getElementById('shop-empty');
var cards=[].slice.call(grid.children),filter='';
cards.forEach(function(c,i){c.dataset.order=i;});
function apply(){
  var term=(q.value||'').trim().toLowerCase(),words=term?term.split(/\s+/):[],shown=0;
  cards.forEach(function(c){
    var ok=(!filter||(' '+c.dataset.cats+' ').indexOf(' '+filter+' ')>-1)&&words.every(function(w){return c.dataset.search.indexOf(w)>-1;});
    c.hidden=!ok;if(ok)shown++;
  });
  var mode=sort.value,sorted=cards.slice();
  if(mode==='low')sorted.sort(function(a,b){return a.dataset.price-b.dataset.price||a.dataset.order-b.dataset.order;});
  if(mode==='high')sorted.sort(function(a,b){return b.dataset.price-a.dataset.price||a.dataset.order-b.dataset.order;});
  if(mode==='new')sorted.sort(function(a,b){return b.dataset.new-a.dataset.new;});
  if(mode==='name')sorted.sort(function(a,b){return a.querySelector('h3').textContent.localeCompare(b.querySelector('h3').textContent);});
  if(mode==='featured')sorted.sort(function(a,b){return a.dataset.order-b.dataset.order;});
  sorted.forEach(function(c){grid.appendChild(c);});
  count.textContent=shown+(shown===1?' product':' products');
  empty.hidden=shown!==0;
}
form.addEventListener('input',apply);
form.addEventListener('change',apply);
form.addEventListener('submit',function(e){e.preventDefault();});
form.addEventListener('click',function(e){
  var b=e.target.closest('button[data-filter]');if(!b)return;
  filter=b.dataset.filter;
  form.querySelectorAll('button[data-filter]').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false');});
  apply();
});
document.getElementById('shop-reset').addEventListener('click',function(){q.value='';filter='';sort.value='featured';
  form.querySelectorAll('button[data-filter]').forEach(function(x){x.setAttribute('aria-pressed',x.dataset.filter===''?'true':'false');});apply();q.focus();});
var params=new URLSearchParams(location.search);
if(params.get('q')){q.value=params.get('q');}
if(params.get('category')){var btn=form.querySelector('button[data-filter="'+params.get('category').replace(/[^a-z0-9-]/g,'')+'"]');if(btn)btn.click();}
apply();
})();
</script>"""


def category_page(c, data, config, fams, images):
    members = [f for f in fams if c["slug"] in f["categories"]]
    path = shop.category_path(c)
    bc, crumb_ld = crumbs([("Shop", "/shop/"), (c["name"], path)])
    listings = sum(len(f["members"]) for f in members)
    rep = next((f for f in members if not images[f["key"]]["generated"]), members[0])
    body = """<section class="shop-cat-hero %(cls)s"><div class="wrap">
%(bc)s
<div class="shop-cat-hero-in">
<div>
<p class="eyebrow">Shop category</p>
<h1>%(name)s</h1>
<p class="lead">%(desc)s</p>
<p class="shop-hero-stats"><span><b>%(n)d</b> product%(s)s</span><span><b>%(l)d</b> Etsy listing%(ls)s</span></p>
</div>
<span class="shop-cat-hero-pic">%(img)s</span>
</div>
%(chips)s
</div></section>
<section class="shop-band"><div class="wrap">
%(grid)s
<p class="shop-visit"><a class="btn ghost" href="/shop/#all-products">&larr; All shop products</a></p>
</div></section>""" % dict(cls=cat_class(c["slug"]), bc=bc, name=esc(c["name"]), desc=esc(c["description"]),
                            n=len(members), s="" if len(members) == 1 else "s", l=listings, ls="" if listings == 1 else "s",
                            img=picture(images[rep["key"]], True), chips=category_chips(config, fams, c["slug"]),
                            grid=grid(members, config, images))
    node = {"@context": "https://schema.org", "@type": "CollectionPage", "name": c["name"], "description": c["description"],
            "url": SITE + path,
            "mainEntity": {"@type": "ItemList", "numberOfItems": len(members),
                           "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f["name"], "url": SITE + f["path"]}
                                               for i, f in enumerate(members)]}}
    info = images[rep["key"]]
    preview = info["preview"] if (ROOT / info["preview"].lstrip("/")).exists() else None
    return shop.page(c["name"], c["description"], path, body + "\n" + crumb_ld, node, preview)


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def edition_difference(p, fam):
    label = p.get("edition", "")
    text = " ".join(p.get("description", []))
    sents = sentences(text)
    inc = [s for s in sents if s.startswith("Included in this edition")]
    if inc:
        line = inc[0]
        extra = []
        if "license" in label.lower():
            extra = [s for s in sents if re.search(r"commercial hosting|may host unlimited", s, re.I)]
        return " ".join([line] + extra[:1])
    key = label.split(",")[0].split(":")[0].strip()
    if key:
        own = [s for s in sents if re.match(r"^%s\b" % re.escape(key), s)]
        if not own:
            first = key.split()[0]
            own = [s for s in sents if re.match(r"^%s\b" % re.escape(first), s) and re.search(r"\b(includes|has|is)\b", s)]
        if own:
            return " ".join(own[:2])
    return p["summary"]


def edition_block(p, fam, multi):
    label = p.get("edition") or shop.display_name(p)
    price = shop.price_label(p)
    diff = edition_difference(p, fam) if multi else ""
    thumb = ""
    if multi and p["images"]:
        thumb = '<a class="shop-edition-thumb" href="%s" tabindex="-1" aria-hidden="true">%s</a>' % (esc(p["url"]), shop.img(p, 0))
    title = label if multi else shop.display_name(p)
    return """<article class="shop-edition" id="edition-%(id)s">
%(thumb)s
<div class="shop-edition-body">
<h3>%(title)s</h3>
%(diff)s
<p class="shop-edition-listing">%(listing)s</p>
</div>
<div class="shop-edition-buy">
%(price)s
%(buy)s
</div>
</article>""" % dict(id=esc(p["etsy_id"]), thumb=thumb, title=esc(title),
                     diff='<p class="shop-edition-diff">%s</p>' % esc(diff) if diff else "",
                     listing=esc(p["title"]),
                     price='<p class="shop-edition-price">%s</p>' % esc(price) if price else "",
                     buy=shop.buy(p, aria=True).replace(">Buy on Etsy<", ">Buy on Etsy<"))


def family_page(fam, data, config, fams, images):
    members = fam["members"]
    multi = len(members) > 1
    c = cat_by_slug(config, fam["primary"])
    path = fam["path"]
    bc, crumb_ld = crumbs([("Shop", "/shop/"), (c["name"], shop.category_path(c)), (fam["name"], path)])
    info = images[fam["key"]]
    lead = members[0]
    alt = lead.get("alternate_name")
    price = from_price(fam)
    n = len(members)
    word = "options" if fam["kind"] == "series" else "editions"
    if multi:
        cta = '<a class="btn" href="#editions">Compare %d %s</a><a class="btn ghost" href="#details">Product details</a>' % (n, word)
    else:
        cta = '%s<a class="btn ghost" href="#details">Product details</a>' % shop.buy(lead)
    cat_links = " · ".join('<a href="%s">%s</a>' % (shop.category_path(x), esc(cat_by_slug(config, x)["name"])) for x in fam["categories"])
    parts = ["""<section class="shop-product %(cls)s"><div class="wrap">
%(bc)s
<div class="shop-product-grid">
<div>
<p class="eyebrow">%(cats)s%(alt)s</p>
<h1>%(name)s</h1>
<p class="lead">%(summary)s</p>
%(price)s
<p class="row">%(cta)s</p>
<p class="shop-note">Buying happens on Etsy, in the MinStylePub shop.</p>
</div>
<figure class="shop-figure%(gen)s">%(img)s</figure>
</div>
</div></section>""" % dict(
        cls=cat_class(fam["primary"]), bc=bc, cats=cat_links, alt=(" · " + esc(alt)) if alt else "",
        name=esc(fam["name"]), summary=esc(lead["summary"]),
        price=('<p class="shop-price">%s <span>%s</span></p>' % (esc(price), esc("%d %s" % (n, word)) if multi else esc((lead.get("format") + " on Etsy") if lead.get("format") else "Price on Etsy"))) if price else "",
        cta=cta, gen=" is-generated" if info["generated"] else "", img=picture(info, True))]

    if multi:
        heading = "Choose an option" if fam["kind"] == "series" else "Compare editions"
        note = "Each option is a separate Etsy listing." if fam["kind"] == "series" else "Editions overlap, so check what each one includes. Each edition is a separate Etsy listing."
        parts.append("""<section class="shop-band alt" id="editions"><div class="wrap">
<div class="shop-heading"><h2>%s</h2><span class="shop-note">%s</span></div>
<div class="shop-editions">%s</div>
</div></section>""" % (heading, esc(note), "\n".join(edition_block(p, fam, True) for p in members)))
    else:
        parts.append('<div id="edition-%s" class="shop-anchor-target"></div>' % esc(lead["etsy_id"]))

    # Gallery: every stored image of every edition, de-duplicated by file name hash.
    figures, seen = [], set()
    for p in members:
        for i in range(len(p["images"])):
            src = shop.image_paths(p, i)
            local = ROOT / src.lstrip("/")
            if any(shop_images._similar(local, other) for other in seen):
                continue
            seen.add(local)
            cap = p["images"][i].get("caption")
            label = p.get("edition") if multi else ""
            caption = " · ".join(x for x in (label, cap) if x)
            figures.append('<figure class="shop-figure"><a href="%s">%s</a>%s</figure>' % (
                src, shop.img(p, i), "<figcaption>%s</figcaption>" % esc(caption) if caption else ""))
    if figures:
        parts.append('<section class="shop-band"><div class="wrap"><h2>Gallery</h2><div class="shop-gallery">%s</div></div></section>' % "".join(figures))

    # Details: shared description paragraphs once, then edition-specific paragraphs.
    def paras(p):
        return p.get("description") or [p["summary"]]
    common = [x for x in paras(lead) if all(x in paras(q) for q in members)]
    details = "".join("<p>%s</p>" % esc(x) for x in (common or paras(lead)))
    parts.append('<section class="shop-band alt" id="details"><div class="wrap shop-copy"><h2>About this product</h2>%s</div></section>' % details)
    if multi:
        blocks = []
        for p in members:
            extra = [x for x in paras(p) if x not in common]
            if extra:
                blocks.append('<details class="shop-edition-details"><summary>%s: listing details</summary>%s</details>' % (
                    esc(p.get("edition") or shop.display_name(p)), "".join("<p>%s</p>" % esc(x) for x in extra)))
        if blocks:
            parts.append('<section class="shop-band"><div class="wrap shop-copy"><h2>Details by %s</h2>%s</div></section>' % (
                "option" if fam["kind"] == "series" else "edition", "".join(blocks)))
    columns = []
    if lead.get("included"):
        columns.append("<div><h2>What's included</h2><ul>%s</ul></div>" % "".join("<li>%s</li>" % esc(x) for x in lead["included"]))
    if lead.get("steps"):
        columns.append("<div><h2>Getting started</h2><ol>%s</ol></div>" % "".join("<li>%s</li>" % esc(x) for x in lead["steps"]))
    if columns:
        parts.append('<section class="shop-band"><div class="wrap shop-two">%s</div></section>' % "".join(columns))
    if lead.get("facts"):
        facts = "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (esc(f["label"]), esc(f["value"])) for f in lead["facts"])
        parts.append('<section class="shop-band alt"><div class="wrap"><h2>Before you buy</h2><dl class="shop-facts">%s</dl></div></section>' % facts)

    related = [f for f in fams if f is not fam and set(f["categories"]) & set(fam["categories"])]
    related += [f for f in fams if f is not fam and f not in related]
    if related:
        parts.append('<section class="shop-band"><div class="wrap"><div class="shop-heading"><h2>You might also like</h2><a class="shop-note" href="%s">More in %s &rarr;</a></div>%s</div></section>' % (
            shop.category_path(c), esc(c["name"]), grid(related[:3], config, images)))
    if multi:
        final_cta = '<a class="btn" href="#editions">Compare %s</a>' % word
        final_price = price
    else:
        final_cta = shop.buy(lead)
        final_price = price
    parts.append("""<section class="shop-band shop-final"><div class="wrap">
<h2>%s</h2>
%s
<p class="row">%s</p>
<p class="shop-note">See the Etsy listing for the current price and availability.</p>
</div></section>""" % (esc(fam["name"]), '<p class="shop-price">%s</p>' % esc(final_price) if final_price else "", final_cta))
    parts.append(crumb_ld)

    offers = []
    for p in members:
        offer = {"@type": "Offer", "url": p["url"], "name": p.get("edition") or shop.display_name(p)}
        if p.get("price") not in (None, ""):
            offer.update(price=str(p["price"]), priceCurrency=p.get("currency", "USD"))
        offers.append(offer)
    node = {"@context": "https://schema.org", "@type": "ProductGroup" if multi else "Product",
            "name": fam["name"], "description": lead["summary"], "url": SITE + path,
            "image": [SITE + info["src"]], "category": c["name"],
            "brand": {"@type": "Brand", "name": "Minimal Style Publishing"}}
    if multi:
        node["productGroupID"] = fam["key"]
        node["hasVariant"] = [dict({"@type": "Product", "name": p["title"], "sku": p["etsy_id"]}, offers=o) for p, o in zip(members, offers)]
    else:
        node["sku"] = lead["etsy_id"]
        node["offers"] = offers[0]
    if alt:
        node["alternateName"] = alt
    preview = info["preview"] if (ROOT / info["preview"].lstrip("/")).exists() else None
    return shop.page(fam["name"], lead["summary"], path, "\n".join(parts), node, preview, members[0]["etsy_id"])


def llms_lines(data, config, fams):
    lines = ["## Shop", "",
             "- [Shop](%s/shop/): printable and digital goods sold in the MinStylePub shop on Etsy: %s" % (SITE, shop.ETSY_SHOP)]
    for c in used_categories(config, fams):
        lines.append("- [%s](%s%s): %s" % (shop.md(c["name"]), SITE, shop.category_path(c), shop.md(c["description"])))
        for f in fams:
            if f["primary"] != c["slug"]:
                continue
            if len(f["members"]) == 1:
                p = f["members"][0]
                price = shop.price_label(p)
                lines.append("  - [%s](%s%s): %s%s Buy on Etsy: %s" % (
                    shop.md(f["name"]), SITE, f["path"], shop.md(p["summary"]), (" Price: %s." % price) if price else "", p["url"]))
            else:
                lines.append("  - [%s](%s%s): %s %s." % (shop.md(f["name"]), SITE, f["path"], shop.md(f["members"][0]["summary"]), from_price(f)))
                for p in f["members"]:
                    price = shop.price_label(p)
                    lines.append("    - %s%s: Buy on Etsy: %s" % (shop.md(p.get("edition") or shop.display_name(p)),
                                                                  (" (%s)" % price) if price else "", p["url"]))
    return lines + [""]
