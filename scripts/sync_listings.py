#!/usr/bin/env python3
"""
Keep every listing page in step with the rebuilt building pages.

    python3 scripts/sync_listings.py

Neighbourhood pages (neighbourhoods/*.html) and the collection pages (pages/*.html)
carry their own copies of each building's floor plan cards.  For every building that
now has a real plan book (a PROJECTS entry with "plans"), this replaces that
building's old cards -- often screenshots -- with cards built from the same images,
names and prices as the building page.  Hidden buildings lose their cards.
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_town_pages as B  # noqa: E402

ROOT = B.ROOT
# the building tag shown on the old cards -> building page slug
TAGS = {
    "The Bedford": "the-bedford",
    "101 Spadina": "101-spadina",
    "8 Temple": "8-temple",
    "8 Temple &middot; Combo": "8-temple",
    "AKRA": "akra",
    "Aqualuna": "aqualuna",
    "South Forest Hill": "south-forest-hill",
    "Q Tower": "q-tower",
    "Alba": "alba",
}
GONE = {"50 Scollard", "XO2"}               # hidden buildings: their cards go
# collection pages only keep the plans that fit them
FILTERS = {
    "pages/1500-to-6000-sqft.html": lambda pl, price: 1500 <= pl["sqft"] <= 6000,
    "pages/under-1800k.html": lambda pl, price: price is not None and price <= 1800000,
}
# a building added to a neighbourhood page that never listed it
ADD = {"neighbourhoods/cn-tower.html": ["q-tower"]}

CARD_START = re.compile(r'[ \t]*<div class="fp-card"')


def cards_in(src):
    """(start, end, html) of every fp-card, matched by div depth."""
    out = []
    for m in CARD_START.finditer(src):
        i, depth = m.end(), 1
        while depth:
            o, c = src.find("<div", i), src.find("</div>", i)
            if o != -1 and o < c:
                depth, i = depth + 1, o + 4
            else:
                depth, i = depth - 1, c + 6
        end = i
        if src[end:end + 1] == "\n":
            end += 1
        out.append((m.start(), end, src[m.start():end]))
    return out


def tag_of(card):
    m = re.search(r'class="fp-building-tag">([^<]*)<', card)
    return m.group(1).strip() if m else ""


_cache = {}


def plans_for(slug):
    if slug not in _cache:
        p = B.PROJECTS[slug]
        plans, pdir = B.load_plans(p)
        prices = B.price_index(p["tables"], plans)
        _cache[slug] = (p, plans, pdir, prices)
    return _cache[slug]


def beds_label(pl):
    b = str(pl["beds"])
    if b.lower().startswith("bach"):
        return "Bachelor"
    n = b.split("+")[0].strip()
    return "%s Bedroom%s" % (n, " + Den" if "den" in b.lower() else "")


def new_card(page, slug, pl, like, key):
    p, plans, pdir, prices = plans_for(slug)
    e = prices.get(pl["slug"])
    price = e["min"] if e else None
    up = os.path.relpath(os.path.join(ROOT, "buildings"), os.path.dirname(os.path.join(ROOT, page))).replace(os.sep, "/")
    base = "%s/%s/%s" % (up, pdir, pl.get("file", pl["slug"]))
    widths = [w for w in (pl.get("_widths") or [480, 800, 1280]) if w <= 1280]
    name = html.unescape(pl["name"])
    level = [x.strip() for x in html.unescape(pl.get("level", "")).split("·") if x.strip()]
    floors = level[0] if level and re.match(r"(Floors?|Levels?|Storeys?|PH|Penthouse)", level[0]) else ""
    rest = " · ".join(level[1:] if floors else level)
    suite = name + (" · " + floors if floors else "")
    sqft = "{:,}".format(pl["sqft"])
    href = "%s/%s.html?plan=%s" % (up, slug, pl["slug"])
    # same attribute order as the browser pages (build_plans_index reads them in this order)
    attrs = []
    for a in ("data-building", "data-closing"):
        m = re.search(r'%s="([^"]*)"' % a, like)
        if m:
            attrs.append('%s="%s"' % (a, m.group(1)))
    attrs += ['data-sqft="%d"' % pl["sqft"], 'data-price="%s"' % (price or "")]
    if "openModal('" in like:
        attrs += ['id="%s"' % key, "onclick=\"openModal('%s')\"" % key]
    pic = ('<picture><source type="image/avif" sizes="(max-width: 900px) 100vw, 46vw" srcset="%s">'
           '<source type="image/webp" sizes="(max-width: 900px) 100vw, 46vw" srcset="%s">'
           '<img src="%s.jpg" alt="%s floor plan" loading="lazy" decoding="async"></picture>' % (
               ", ".join("%s-%d.avif %dw" % (base, w, w) for w in widths),
               ", ".join("%s-%d.webp %dw" % (base, w, w) for w in widths),
               base, html.escape("%s %s" % (B.PROJECTS[slug]["name"].replace("&amp;", "&"), name), quote=True)))
    tag = html.unescape(B.PROJECTS[slug]["name"])
    lines = ['    <div class="fp-card" %s>' % " ".join(attrs),
             '      <div class="fp-image">%s</div>' % pic,
             '      <div class="fp-info">',
             '        <div class="fp-building-tag">%s</div>' % html.escape(tag),
             '        <div class="fp-suite">%s</div>' % html.escape(suite),
             '        <div class="fp-type">%s</div>' % beds_label(pl)]
    if rest:
        lines.append('        <div class="fp-exposure">%s</div>' % html.escape(rest))
    lines.append('        <div class="fp-meta"><span class="fp-sqft">%s sq ft</span><span class="fp-price">%s</span></div>'
                 % (sqft, B._money(price) if price else "Price on request"))
    if 'class="fp-rebate"' in like:
        if e and e.get("net"):
            lines.append('        <span class="fp-rebate"><span class="fp-rebate-label">Net of HST rebate </span>%s</span>'
                         % B._money(e["net"]))
        else:
            lines.append('        <span class="fp-rebate"><span class="fp-rebate-label">Contact for HST calculation</span></span>')
    m = re.search(r'<div class="fp-closing-tag">([^<]*)</div>', like)
    if m:
        lines.append('        <div class="fp-closing-tag">%s</div>' % m.group(1))
    if "fp-view-building" in like:
        lines.append('        <a href="%s" class="fp-view-building" onclick="event.stopPropagation()">View Building &rarr;</a>' % href.split("?")[0])   # the building itself, not the same plan
    lines += ['      </div>', '    </div>', '']
    data = None
    if "openModal('" in like:
        data = ("    '%s': { building: %s, suite: %s, type: %s, size: '%s sq ft', exposure: %s, floors: %s, "
                "floor: %s, view: %s, price: %s, promo: null, savings: null, img: '%s.jpg', buildingUrl: '%s' }," % (
                    key, js(tag), js(name), js(beds_label(pl)), sqft, js(rest), js(floors), js(floors), js(rest),
                    js(B._money(price) if price else "Price on request"), base, href))
    return "\n".join(lines), data


def js(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"


def sync(page):
    path = os.path.join(ROOT, page)
    src = open(path, encoding="utf-8").read()
    cards = cards_in(src)
    if not cards:
        return 0
    flt = FILTERS.get(page)
    hits = {}                       # slug -> [(start, end, html)]
    drop = []
    for c in cards:
        t = tag_of(c[2])
        if t in TAGS and B.PROJECTS.get(TAGS[t], {}).get("plans"):
            hits.setdefault(TAGS[t], []).append(c)
        elif t in GONE:
            drop.append(c)
    for slug in ADD.get(page, []):
        if slug not in hits and cards:
            hits[slug] = []
    if not hits and not drop:
        return 0
    old_keys = set()
    edits = []                      # (start, end, replacement)
    datas = []
    for c in drop:
        k = re.search(r"openModal\('([^']+)'\)", c[2])
        if k:
            old_keys.add(k.group(1))
        edits.append((c[0], c[1], ""))
    for slug, olds in hits.items():
        like = olds[0][2] if olds else cards[-1][2]
        for c in olds:
            k = re.search(r"openModal\('([^']+)'\)", c[2])
            if k:
                old_keys.add(k.group(1))
        p, plans, pdir, prices = plans_for(slug)
        chosen = []
        for pl in sorted(plans, key=lambda x: (x["sqft"], x["slug"])):
            e = prices.get(pl["slug"])
            if flt and not flt(pl, e["min"] if e else None):
                continue
            chosen.append(pl)
        block, keys = [], []
        for pl in chosen:
            key = "%s-%s" % (slug, pl["slug"])
            card, data = new_card(page, slug, pl, like, key)
            block.append(card)
            if data:
                datas.append(data)
        at = olds[0][0] if olds else cards[-1][1]
        if olds:
            edits.append((olds[0][0], olds[0][1], "\n".join(block)))
            for c in olds[1:]:
                edits.append((c[0], c[1], ""))
        else:
            edits.append((at, at, "\n".join(block)))
    for a, b, r in sorted(edits, key=lambda x: -x[0]):
        src = src[:a] + r + src[b:]
    # the page's plan data (for the pop-up): drop old entries, add new ones
    pm = re.search(r"(?:const|var|let) plans = \{", src)
    if pm:
        lines = src.split("\n")
        keep = []
        for ln in lines:
            m = re.match(r"\s*'([^']+)'\s*:\s*\{\s*building:\s*'([^']*)'", ln)
            if m and (m.group(1) in old_keys or m.group(2) in GONE):
                continue
            keep.append(ln)
        src = "\n".join(keep)
        src = re.sub(r"((?:const|var|let) plans = \{)", lambda m: m.group(1) + "\n" + "\n".join(datas), src, count=1)
    src = re.sub(r"\n(?:[ \t]*\n){2,}", "\n\n", src)      # no piles of blank lines where cards went
    open(path, "w", encoding="utf-8").write(src)
    return sum(len(v) for v in hits.values())


COMPACT = """
    /* compact-top: the floor plans start near the top of the screen */
    .page-header { padding: 1.5rem 3rem 1.25rem; display: grid; grid-template-columns: 1fr auto; column-gap: 3rem; align-items: end; }
    .page-header > *:not(.page-stats) { grid-column: 1; }
    .page-header .page-eyebrow { margin-bottom: 0.4rem; }
    .page-header .page-title { font-size: clamp(1.9rem, 3vw, 2.6rem); margin-bottom: 0.4rem; }
    .page-header .page-desc { font-size: 0.88rem; line-height: 1.55; max-width: 640px; }
    .page-header .page-stats { grid-column: 2; grid-row: 1 / span 4; margin-top: 0; gap: 2rem; }
    .sqft-section { padding-top: 1.5rem; }
    .sqft-header { margin-bottom: 1rem; padding-bottom: 0.75rem; }
    @media (max-width: 900px) {
      .page-header { grid-template-columns: 1fr; padding: 1.25rem 1.25rem 1rem; }
      .page-header .page-stats { grid-column: 1; grid-row: auto; margin-top: 0.9rem; gap: 1.5rem; }
      .sqft-section { padding-top: 1.25rem; }
    }
    /* end compact-top */"""


# building page and lead image for buildings without a rebuilt page (paths from neighbourhoods/)
OLD_PAGES = {
    "11 Yorkville": ("11-yorkville", "images/yorkville-11-view-62.jpg"),
    "King Toronto": ("king-toronto", "images/king-ph-2.jpg"),
    "King Toronto Penthouse": ("king-toronto-penthouse", "images/king-ph-2.jpg"),
    "The Well": ("the-well", "images/the-well-exterior-signature.jpg"),
    "Concord Canada House": ("concord-canada-house", "images/ch-photo-cn-tower-night.jpg"),
    "The Grand": ("the-grand", "images/the-grand-exterior.jpg"),
    "Universal City East": ("universal-city-east", None),
}
# the outside of each building, for the projects square (images/towns names)
EXTERIOR = {
    "8-temple": "8-temple-hero", "akra": "akra-exterior", "south-forest-hill": "south-forest-hill-hero",
    "101-spadina": "101-spadina-tower", "q-tower": "q-tower-exterior", "the-bedford": "the-bedford-tower",
    "aqualuna": "aqualuna-exterior", "exhale": "exhale-hero", "westshore-long-branch": "westshore-hero",
    "alba": "alba-hero", "exhale-towns": "exhale-towns-hero", "south-banks": "south-banks-hero",
    "aura-lakeview-towns": None, "pier-house-towns": None,
}
OUTSIDE = re.compile(r"(exterior|tower|street|aerial|archway|evening|portico|cochere|entry|entrance|balconies|hero)", re.I)
OLD_PAGES_EXT = {"King Toronto Penthouse": "images/king-ph-2.jpg"}


def exterior_pic(slug, prefix, alt):
    """<picture> of the building's outside, or None."""
    name = EXTERIOR.get(slug) or (B.PROJECTS.get(slug, {}).get("hero") if slug in B.PROJECTS else None)
    if not name:
        return None
    return B.picture(name, alt, "(max-width: 700px) 100vw, 50vw", B.CARD_W, cls="sc-proj-img",
                     prefix=prefix).replace("\n      ", "")


SC_EXTRA = """<style>
  .sc { --navy: #002244; border-bottom: 1px solid var(--border, #e5e0d6); }
  .sc-photos .sc-cap b { color: #fff; }
  .sc-photos .sc-cap span { color: rgba(255,255,255,0.85); }
  .sc-photos .sc-cap i { color: #fff; }
  .sc-proj-img { width: 100%; height: 100%; object-fit: cover; display: block; }
</style>
<script>
document.addEventListener('click', function (e) {
  var s = e.target.closest('.sc-plans .sc-slide[data-card]'); if (!s) return;
  e.preventDefault();
  var c = document.querySelectorAll('.fp-card')[+s.getAttribute('data-card')]; if (c) c.click();
});
</script>
"""


def _strip(t):
    return html.unescape(re.sub(r"<[^>]+>", "", t or "")).strip()


def showcase(page, src):
    """Two swipeable squares under the header: the projects, and a mix of their floor plans."""
    cards = [c[2] for c in cards_in(src)]
    groups = {}
    for i, c in enumerate(cards):
        t = re.sub(r"\s*(&middot;|·)\s*Combo$", "", tag_of(c))
        groups.setdefault(t, []).append((i, c))
    projects = []
    for t, items in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        prices = [int(m.group(1)) for _, c in items for m in [re.search(r'data-price="(\d+)"', c)] if m and int(m.group(1)) > 0]
        slug = TAGS.get(t) or TAGS.get(html.unescape(t)) or OLD_PAGES.get(html.unescape(t), (None,))[0]
        if not slug:
            continue
        if slug in B.PROJECTS or slug in EXTERIOR:
            img = exterior_pic(slug, "../buildings/images/towns/", html.unescape(t))
        else:
            f = OLD_PAGES[html.unescape(t)][1]
            if not f:
                continue
            img = '<img class="sc-proj-img" src="%s" alt="%s" loading="lazy" decoding="async">' % (f, html.escape(html.unescape(t)))
        count = len(items)
        extra = []
        if len(groups) <= 2 and slug in B.PROJECTS:
            # one or two projects: their renderings fill the square instead of a lone slide
            first = EXTERIOR.get(slug)
            extra = [(B.picture(n, a, "(max-width: 700px) 100vw, 50vw", B.CARD_W, cls="sc-proj-img",
                                prefix="../buildings/images/towns/").replace("\n      ", ""), a)
                     for n, a in B.PROJECTS[slug].get("gallery", []) if OUTSIDE.search(n) and n != first][:6]
        projects.append('      <a class="sc-slide" href="../buildings/%s.html">%s<div class="sc-cap"><b>%s</b>'
                        '<span>%d floor plan%s</span><i>%s</i></div></a>' % (
                            slug, img, t, count, "" if count == 1 else "s",
                            ("From " + B._money(min(prices))) if prices else "Price on request"))
        for pic, alt in extra:
            projects.append('      <a class="sc-slide" href="../buildings/%s.html">%s<div class="sc-cap"><b>%s</b><span>%s</span></div></a>'
                            % (slug, pic, t, alt))
    # plans: clean drawings first, mid-size first within each project, then round-robin across projects
    queues = []
    for t, items in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        sq = sorted(int(re.search(r'data-sqft="(\d+)"', c).group(1) or 0) for _, c in items if re.search(r'data-sqft="(\d+)"', c))
        mid = sq[len(sq) // 2] if sq else 0
        big = lambda x: int((re.search(r'data-sqft="(\d+)"', x[1]) or re.search("(0)", "0")).group(1)) >= SC_MIN_SQFT
        clean = [x for x in items if "/images/plans/" in x[1] and big(x)]
        rest = [x for x in items if "/images/plans/" not in x[1] and big(x)]
        key = lambda x: abs(int((re.search(r'data-sqft="(\d+)"', x[1]) or re.search("()", "")).group(1) or 0) - mid)
        queues.append(sorted(clean, key=key) + sorted(rest, key=key))
    picked = []
    while len(picked) < 18 and any(queues):
        for q in queues:
            if q and len(picked) < 18:
                picked.append(q.pop(0))
    slides = []
    for i, c in picked:
        pic = re.search(r"<picture>.*?</picture>", c, re.S)
        if not pic:
            continue
        pic = re.sub(r'sizes="[^"]*"', 'sizes="(max-width: 700px) 100vw, 50vw"', pic.group(0))
        price = _strip((re.search(r'class="fp-price">(.*?)</span>', c) or re.search("()", "")).group(1))
        slides.append('      <a class="sc-slide" href="#" data-card="%d">%s<div class="sc-cap"><b>%s</b><span>%s</span><i>%s</i></div></a>' % (
            i, pic, html.escape(_strip((re.search(r'class="fp-suite">(.*?)</div>', c) or re.search("()", "")).group(1))),
            html.escape(html.unescape(tag_of(c))), html.escape(price)))
    if not projects or not slides:
        return ""
    box = ('    <div class="sc-box %s">\n      <div class="sc-tag">%s</div><div class="sc-count">1 / %d</div><div class="sc-hint">Swipe for more &rsaquo;</div>\n'
           '      <div class="sc-track">\n%s\n      </div>\n'
           '      <button type="button" class="sc-nav sc-prev" aria-label="Previous">&lsaquo;</button>'
           '<button type="button" class="sc-nav sc-next" aria-label="Next">&rsaquo;</button>\n    </div>')
    return ("<!-- nb-showcase:start -->\n"
            '<section class="sc" aria-label="Projects and floor plans">\n  <div class="sc-grid">\n'
            + box % ("sc-photos", ("Projects &middot; tap to view" if len(groups) > 2 else "Renderings &middot; tap for the building"), len(projects), "\n".join(projects)) + "\n"
            + box % ("sc-plans", "Floor plans &middot; tap to enlarge", len(slides), "\n".join(slides)) + "\n"
            + "  </div>\n</section>\n" + B.SHOWCASE_ASSETS + SC_EXTRA + "<!-- nb-showcase:end -->")


def tidy(page):
    """Counts that match the cards, a short header, and the standard logo."""
    path = os.path.join(ROOT, page)
    src = open(path, encoding="utf-8").read()
    o = src
    cards = [c[2] for c in cards_in(src)]
    if cards and 'class="page-stats"' in src:
        tags = {re.sub(r"\s*(&middot;|·)\s*Combo$", "", tag_of(c)) for c in cards}
        prices = [int(m.group(1)) for c in cards for m in [re.search(r'data-price="(\d+)"', c)] if m and int(m.group(1)) > 0]
        low = min(prices) if prices else 0
        frm = ("$%dK+" % (low // 1000)) if low < 1000000 else ("$%.1fM+" % (low / 1e6)).replace(".0M", "M")
        src = re.sub(r'(<div class="stat-val">)[^<]*(</div><div class="stat-lbl">Buildings listed)', r"\g<1>%d\2" % len(tags), src)
        src = re.sub(r'(<div class="stat-val">)[^<]*(</div><div class="stat-lbl">Floor plans)', r"\g<1>%d\2" % len(cards), src)
        if low:
            src = re.sub(r'(<div class="stat-val">)[^<]*(</div><div class="stat-lbl">Starting from)', r"\g<1>%s\2" % frm, src)
        src = re.sub(r'(<div class="sqft-count">)\d+ floor plans', r"\g<1>%d floor plans" % len(cards), src)
    if 'class="page-header"' in src:
        a, b = src.find("/* compact-top"), src.find("/* end compact-top */")
        if a != -1:
            src = src[:src.rfind("\n", 0, a)] + COMPACT + src[b + len("/* end compact-top */"):]
        else:
            src = src.replace("</style>", COMPACT + "\n  </style>", 1)
    if page.startswith("neighbourhoods/") and 'class="page-header"' in src and cards:
        a, b = src.find("<!-- nb-showcase:start -->"), src.find("<!-- nb-showcase:end -->")
        if a != -1:
            src = src[:a] + src[b + len("<!-- nb-showcase:end -->"):].lstrip("\n")
        block = showcase(page, src)
        if block:
            h = src.find('<div class="page-header">')
            i, depth = h + 4, 1
            while depth:
                o, c = src.find("<div", i), src.find("</div>", i)
                if o != -1 and o < c:
                    depth, i = depth + 1, o + 4
                else:
                    depth, i = depth - 1, c + 6
            src = src[:i] + "\n\n" + block + "\n" + src[i:].lstrip("\n")
    src = src.replace('class="nav-logo">CondosAround<span style="color:#002244;"></span>com</a>',
                      'class="nav-logo">Condos<em>Around</em></a>')
    if src != o:
        open(path, "w", encoding="utf-8").write(src)


SC_MIN_SQFT = 895          # the floor plan squares only show plans this size and up

# homepage order: Toronto first, then Mississauga, then Pickering
REGION = {"Square One": 1, "Dixie & Lakeshore": 1, "Pickering GO": 2}


def homepage():
    """Projects and floor plans squares on the homepage, from js/plans-index.json."""
    import json
    path = os.path.join(ROOT, "index.html")
    src = open(path, encoding="utf-8").read()
    data = json.load(open(os.path.join(ROOT, "js", "plans-index.json"), encoding="utf-8"))
    by = {}
    for x in data:
        by.setdefault(re.sub(r"\s*·\s*Combo$", "", x["b"]), []).append(x)
    projects = []
    order = lambda kv: (REGION.get(kv[1][0]["h"], 0), -len(kv[1]))
    for b, items in sorted(by.items(), key=order):
        slug = re.sub(r"\.html.*$", "", items[0]["u"].split("/")[-1])
        if slug in B.PROJECTS or slug in EXTERIOR:
            img = exterior_pic(slug, "buildings/images/towns/", b)
            if not img:
                continue
        else:
            old = [v for k, v in OLD_PAGES.items() if v[0] == slug]
            if not old or not old[0][1]:
                continue
            img = '<img class="sc-proj-img" src="%s" alt="%s" loading="lazy" decoding="async">' % (
                os.path.normpath("neighbourhoods/" + old[0][1]), html.escape(b))
        prices = [x["p"] for x in items if x["p"]]
        projects.append('      <a class="sc-slide" href="buildings/%s.html" data-b="%s">%s<div class="sc-cap"><b>%s</b><span>%s &middot; %d floor plan%s</span><i>%s</i></div></a>' % (
            slug, html.escape(b, quote=True), img, html.escape(b), html.escape(items[0]["h"]), len(items), "" if len(items) == 1 else "s",
            ("From " + B._money(min(prices))) if prices else "Price on request"))
    queues = []
    for b, items in sorted(by.items(), key=order):
        clean = [x for x in items if x.get("v") == 2 and x["p"] and x["s"] >= SC_MIN_SQFT]
        if not clean:
            continue
        sq = sorted(x["s"] for x in clean)
        mid = sq[len(sq) // 2]
        queues.append(sorted(clean, key=lambda x: abs(x["s"] - mid)))
    picked = []
    for r in (0, 1, 2):
        qs = [q for q in queues if q and REGION.get(q[0]["h"], 0) == r]
        while len(picked) < 60 and any(qs):
            for q in qs:
                if q and len(picked) < 60:
                    picked.append(q.pop(0))
    slides = []
    for x in picked:
        slides.append('      <a class="sc-slide" href="%s" data-u="%s"><picture>'
                      '<source type="image/avif" sizes="(max-width: 700px) 100vw, 50vw" srcset="%s-480.avif 480w, %s-800.avif 800w, %s-1280.avif 1280w">'
                      '<source type="image/webp" sizes="(max-width: 700px) 100vw, 50vw" srcset="%s-480.webp 480w, %s-800.webp 800w, %s-1280.webp 1280w">'
                      '<img src="%s-800.webp" alt="%s floor plan" loading="lazy" decoding="async"></picture>'
                      '<div class="sc-cap"><b>%s</b><span>%s &middot; %s sq ft</span><i>%s</i></div></a>' % (
                          x["u"], x["u"], *([x["img"]] * 7), html.escape(x["n"]),
                          html.escape(x["n"]), html.escape(x["b"]), "{:,}".format(x["s"]), B._money(x["p"])))
    box = ('    <div class="sc-box %s">\n      <div class="sc-tag">%s</div><div class="sc-count">1 / %d</div><div class="sc-hint">Swipe for more &rsaquo;</div>\n'
           '      <div class="sc-track">\n%s\n      </div>\n'
           '      <button type="button" class="sc-nav sc-prev" aria-label="Previous">&lsaquo;</button>'
           '<button type="button" class="sc-nav sc-next" aria-label="Next">&rsaquo;</button>\n    </div>')
    block = ("<!-- home-showcase:start -->\n"
             '<section class="sc" aria-label="Projects and floor plans">\n  <div class="sc-grid">\n'
             + box % ("sc-photos", "Projects &middot; tap to view", len(projects), "\n".join(projects)) + "\n"
             + box % ("sc-plans", "Floor plans &middot; tap to enlarge", len(slides), "\n".join(slides)) + "\n"
             + "  </div>\n</section>\n" + B.SHOWCASE_ASSETS
             + """<style>
  .sc { --navy: #002244; padding: 28px 60px 0; }
  .sc-photos .sc-cap b, .sc-photos .sc-cap i { color: #fff; }
  .sc-photos .sc-cap span { color: rgba(255,255,255,0.85); }
  .sc-proj-img { width: 100%; height: 100%; object-fit: cover; display: block; }
  @media (max-width: 768px) { .sc { padding: 16px 10px 0; } }
  /* no "Projects" label on the homepage photos square; the swipe hint takes its spot */
  .sc .sc-photos .sc-tag { display: none; }
  .sc .sc-photos .sc-hint { top: 1rem; }
</style>
<!-- home-showcase:end -->""")
    a, b = src.find("<!-- home-showcase:start -->"), src.find("<!-- home-showcase:end -->")
    if a != -1:
        src = src[:a] + block + src[b + len("<!-- home-showcase:end -->"):]
    else:
        i = src.find("</header>", src.find('<header class="mini">')) + len("</header>")
        src = src[:i] + "\n\n" + block + src[i:]
    open(path, "w", encoding="utf-8").write(src)


SWIPE_TAG = '<script src="../js/swipe-rows.js?v=1" defer></script>'


def add_swipe():
    """Every building page loads the shared swipe rows (floor plans, then photos)."""
    import glob
    for path in glob.glob(os.path.join(ROOT, "buildings", "*.html")):
        if os.path.basename(path) in ("map.html", "8-temple-info.html"):
            continue
        src = open(path, encoding="utf-8").read()
        new = re.sub(r'<script src="\.\./js/swipe-rows\.js[^"]*" defer></script>\n?', "", src)
        new = new.replace("</body>", SWIPE_TAG + "\n</body>", 1)
        if new != src:
            open(path, "w", encoding="utf-8").write(new)


def main():
    _main()
    rename_all()
    add_swipe()


def _main():
    pages = sorted(["neighbourhoods/" + f for f in os.listdir(os.path.join(ROOT, "neighbourhoods")) if f.endswith(".html")]
                   + ["pages/" + f for f in os.listdir(os.path.join(ROOT, "pages")) if f.endswith(".html")])
    for page in pages:
        if page.endswith("dixie-lakeshore.html"):
            continue                # generated by build_dixie_lakeshore / build_town_pages
        n = sync(page)
        tidy(page)
        if n:
            src = open(os.path.join(ROOT, page), encoding="utf-8").read()
            print("  %-42s %d cards now" % (page, src.count('<div class="fp-card"')))




# ---------- every plan shown by its size, on the hand-built pages too ----------
NAME_EL = re.compile(r'(<(?:div|span)[^>]*class="(?:fp-suite|fp-name|plan-label|plan-name)"[^>]*>)(.*?)(</(?:div|span)>)', re.S)
CARD_OPEN = re.compile(r'<div class="fp-card|<figure class="plan|class="fp-row"|class="plan-card"')
SQFT_TXT = re.compile(r'([\d]{1,2},\d{3}|\d{3,4})\s*(?:sq\.?\s*ft|SF\b|sf\b|square f|ft&sup2;|ft²)', re.I)
OUTDOOR = re.compile(r"(balcony|terrace|patio|outdoor|yard|garden)\W{0,3}$", re.I)


def _rename_first(text, sqft):
    parts = re.split(r"\s*(?:&middot;|·|\\u00b7)\s*", text)
    new = B.size_name(parts[0], sqft)
    if new == parts[0]:
        return text
    sep = " &middot; " if "&middot;" in text else " · "
    # later segments that are codes too ("Home 1202 N", "Plan 05") go; descriptions stay
    code = lambda x: bool(re.match(r"(Suite|Plan|Home|Unit|PH\b|PH\.|TH-|Q\d)", x)) or (
        bool(re.fullmatch(r"[A-Z0-9][A-Z0-9+\-.]{0,7}", x)) and not re.fullmatch(r"[NSEW]{1,3}", x) and re.search(r"\d", x) is not None)
    rest = [x for x in parts[1:] if x and not code(x) and x != new]
    return sep.join([new] + rest)


def rename_codes(path):
    src = open(path, encoding="utf-8").read()
    o = src
    starts = [m.start() for m in CARD_OPEN.finditer(src)]

    def sub(m):
        pos = m.start()
        before = [s for s in starts if s <= pos]
        a = before[-1] if before else max(0, pos - 1500)
        b = min(len(src), pos + 1500)
        nxt = [s for s in starts if s > pos]
        if nxt:
            b = min(b, nxt[0])
        win = src[a:b]
        d = re.search(r'data-sqft="(\d+)"', win)
        sq = d.group(1) if d else None
        if not sq:
            f = re.search(r'class="fp-sqft">\s*([\d,]+)', src[pos:b])
            sq = f.group(1).replace(",", "") if f else None
        if not sq:
            after = re.sub(r"<[^>]+>", " ", src[m.end():b])
            for t in SQFT_TXT.finditer(after):
                if not OUTDOOR.search(after[max(0, t.start() - 25):t.start()]):
                    sq = t.group(1).replace(",", "")
                    break
        if not sq:
            return m.group(0)
        return m.group(1) + _rename_first(m.group(2), sq) + m.group(3)

    src = NAME_EL.sub(sub, src)
    # figure data-name next to a size in data-spec (hand-built pages in the generated style)
    src = re.sub(r'data-name="([^"]*)"( data-spec="[^"]*?([\d,]{3,6}) sq ft)',
                 lambda m: 'data-name="%s"%s' % (B.size_name(m.group(1), m.group(3)), m.group(2)), src)
    # pop-up data: suite: 'Suite 2305', ... size: '1,234 sq ft'
    def js_line(m):
        line = m.group(0)
        sz = re.search(r"size:\s*'([\d,]+)\s*sq", line)
        if not sz:
            return line
        return re.sub(r"(suite:\s*')([^']*)(')", lambda k: k.group(1) + _rename_first(k.group(2), sz.group(1)) + k.group(3), line, count=1)
    src = re.sub(r"^.*suite:\s*'[^']*'.*$", js_line, src, flags=re.M)
    if src != o:
        open(path, "w", encoding="utf-8").write(src)
        return True
    return False


def rename_all():
    gen = set(B.ORDER + B.EXTRA_PAGES)
    files = (["buildings/%s" % f for f in os.listdir(os.path.join(ROOT, "buildings"))
              if f.endswith(".html") and f[:-5] not in gen]
             + ["neighbourhoods/%s" % f for f in os.listdir(os.path.join(ROOT, "neighbourhoods")) if f.endswith(".html")]
             + ["pages/%s" % f for f in os.listdir(os.path.join(ROOT, "pages")) if f.endswith(".html")])
    for f in sorted(files):
        if rename_codes(os.path.join(ROOT, f)):
            print("  plan names by size:", f)


if __name__ == "__main__":
    main()
    homepage()
