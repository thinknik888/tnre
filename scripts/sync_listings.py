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
        lines.append('        <a href="%s" class="fp-view-building" onclick="event.stopPropagation()">View Building &rarr;</a>' % href)
    lines += ['      </div>', '    </div>', '']
    data = None
    if "openModal('" in like:
        data = ("    '%s': { building: %s, suite: %s, type: %s, size: '%s sq ft', exposure: %s, floors: %s, "
                "price: %s, promo: null, savings: null, img: '%s.jpg', buildingUrl: '%s' }," % (
                    key, js(tag), js(name), js(beds_label(pl)), sqft, js(rest), js(floors),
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
    if "const plans = {" in src:
        lines = src.split("\n")
        keep = []
        for ln in lines:
            m = re.match(r"\s*'([^']+)'\s*:\s*\{\s*building:\s*'([^']*)'", ln)
            if m and (m.group(1) in old_keys or m.group(2) in GONE):
                continue
            keep.append(ln)
        src = "\n".join(keep)
        src = src.replace("const plans = {", "const plans = {\n" + "\n".join(datas), 1)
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
    src = src.replace('class="nav-logo">CondosAround<span style="color:#002244;"></span>com</a>',
                      'class="nav-logo">Condos<em>Around</em></a>')
    if src != o:
        open(path, "w", encoding="utf-8").write(src)


def main():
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


if __name__ == "__main__":
    main()
