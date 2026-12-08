#!/usr/bin/env python3
"""
The opening of every building page, the same way the homepage opens:

    blue header  (building name and its facts; no hero photo)
    size buttons (All, Under 500, 500-700, 700-1,000, 1,000+, Penthouses where there are any)
    two squares  (photos to swipe on the left, floor plans to swipe on the right)

Everything that was below the hero (floor plans, price lists, details) stays as it was.

Runs after the pages are built (sync_listings.main calls run()); safe to run again.
Pages the generator writes get their hero swapped for the header; hand-built pages
keep their old hero in the file but hidden, with the header placed above it.
"""
import glob
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_town_pages as B  # noqa: E402

ROOT = B.ROOT
SKIP = {"map.html", "8-temple-info.html"}
IMG = "../neighbourhoods/images/"

# Hand-built pages: what the header says, which old block to hide, and where the photos come from.
HAND = {
    "concord-canada-house": dict(
        hide=".hero", eyebrow="Concord Adex &middot; CityPlace &middot; CN Tower",
        name="Concord Canada House", addr="1 &amp; 3 Concord CityPlace Way, Toronto",
        facts=[("From", "$482,000"), ("Floor plans", "43"), ("East Tower", "68 storeys"),
               ("West Tower", "79 storeys"), ("Penthouses", "Floors 69&ndash;70 &amp; 80&ndash;81")],
        photos=["ch-social-01.jpg", "ch-social-02.jpg", "ch-cn-tower-night-clean.jpg", "ch-maple-leaf-clean.jpg",
                "ch-east-view-clean.jpg", "ch-balcony-lake-view-clean.jpg", "ch-balcony-clean.jpg",
                "ch-living-room-clean.jpg", "ch-sky-pool-clean.jpg", "ch-sky-lounge-clean.jpg",
                "ch-sky-gym-clean.jpg", "ch-amenity-kitchen-clean.jpg"]),
    "11-yorkville": dict(
        hide=".building-hero", eyebrow="Metropia &middot; RioCan Living &middot; Yorkville",
        name="11 Yorkville", addr="11 Yorkville Ave, Toronto",
        facts=[("From", "$930K promo"), ("Storeys", "65"), ("Units", "593"), ("Walk Score", "100"),
               ("Transit Score", "97"), ("Completed", "2025")],
        photos=["yorkville-11-view-62.jpg", "pool.png", "view-62.png"]),
    "king-toronto": dict(
        hide=".hero", eyebrow="Westbank &amp; Allied &middot; Bjarke Ingels Group &middot; King West",
        name="King Toronto", addr="489 King St W, Toronto", badge="94% sold &middot; only 30 homes remain",
        facts=[("Suites", "440"), ("Storeys", "16"), ("Size", "555&ndash;4,264 sq ft"), ("Closing", "2026")],
        photos="page"),
    "king-toronto-penthouse": dict(
        hide="section.hero", eyebrow="King Toronto &middot; The Penthouse Collection",
        name="The Penthouse Collection", addr="489 King St W, Toronto", badge="Final release &middot; 94% sold",
        facts=[("Residences", "6 custom homes"), ("Available", "2"), ("Size", "2,026 &ndash; 2,919 sq ft"),
               ("From", "$7,799,990")],
        photos="page"),
    "the-well": dict(
        hide=".hero", eyebrow="Tridel &middot; King West",
        name="The Well", addr="Front St W &amp; Spadina Ave, Toronto",
        desc="Toronto&rsquo;s most ambitious mixed-use development: 7.8 acres at Front, Spadina and Wellington. "
             "Two series of residences: the Classic Series towers on Front Street and the 14-storey Signature Series on Wellington.",
        facts=[("Completed", "2024"), ("Condo towers", "3"), ("Signature suites", "98"), ("Walk Score", "99"),
               ("Transit Score", "100")],
        photos="page"),
    "the-grand": dict(
        hide=".hero", eyebrow="Chestnut Hill Developments &middot; Pickering",
        name="The Grand at Universal City", addr="1474 Bayly St, Pickering &middot; steps from Pickering GO",
        badge="Builder covers mortgage, property taxes &amp; maintenance fees for 3 years",
        facts=[("From", "$593K"), ("Suites", "482"), ("Storeys", "37"), ("Closing", "2028"), ("Avg $/sq ft", "$1,180")],
        photos="page"),
    "universal-city-east": dict(
        hide=".page-header", eyebrow="Chestnut Hill Developments &middot; Pickering",
        name="Universal City East", addr="Universal City, Pickering &middot; steps from Pickering GO",
        facts=[("From", "$819K"), ("Suites", "320"), ("Storeys", "27"), ("Closing", "2026"), ("Avg $/sq ft", "$1,006")],
        photos="page"),
}
# Alba is hand-built but already opens with a facts bar: it gets the header above that bar.
ALBA = dict(eyebrow="Edenshaw &middot; Downtown Mississauga", name="Alba", addr="1 Fairview Road East, Mississauga")

RANGES = [("lt500", "Under 500 sq ft"), ("500", "500 &ndash; 700 sq ft"), ("700", "700 &ndash; 1,000 sq ft"),
          ("1000", "1,000+ sq ft"), ("ph", "Penthouses")]


def in_range(key, sqft, ph):
    return {"lt500": 0 < sqft < 500, "500": 500 <= sqft < 700, "700": 700 <= sqft < 1000,
            "1000": sqft >= 1000, "ph": ph}[key]


CSS = """<style>
/* bt:start: blue header, size buttons and the two squares (scripts/building_top.py) */
.bt-head { background: #002244; color: #fff; padding: 26px 3rem 24px; }
.bt-badge { display: inline-block; background: #c9a84c; color: #17130a; font-size: 10.5px; font-weight: 600; letter-spacing: 0.1em;
            text-transform: uppercase; padding: 6px 10px; border-radius: 3px; margin-bottom: 12px; }
.bt-eyebrow { font-size: 10px; letter-spacing: 0.18em; text-transform: uppercase; color: rgba(255,255,255,0.5); margin-bottom: 8px; }
.bt-title { font-family: 'Cormorant Garamond', serif; font-size: clamp(28px, 3.4vw, 44px); font-weight: 400; color: #fff; line-height: 1.08; margin: 0; }
.bt-addr { font-size: 13px; color: rgba(255,255,255,0.6); margin-top: 8px; }
.bt-desc { font-size: 13.5px; line-height: 1.6; color: rgba(255,255,255,0.72); margin: 10px 0 0; max-width: 760px; }
.bt-facts { display: flex; flex-wrap: wrap; gap: 14px 34px; margin-top: 18px; padding-top: 16px; border-top: 1px solid rgba(255,255,255,0.12); }
.bt-fact span { display: block; font-size: 9.5px; letter-spacing: 0.16em; text-transform: uppercase; color: rgba(255,255,255,0.45); }
.bt-fact b { display: block; font-family: 'Cormorant Garamond', serif; font-size: 21px; font-weight: 400; color: #e0c77d; margin-top: 3px; }
.bt-head + .facts { background: #002244; border-top: 1px solid rgba(255,255,255,0.1); }
.bt-chips { display: flex; flex-wrap: wrap; gap: 10px; padding: 0 0 18px; }
.bt-chip { font: 500 13px/1 'Outfit', system-ui, sans-serif; color: #2b2b2b; background: #fff; border: 1px solid #e3ddd1;
           padding: 11px 16px; border-radius: 2px; cursor: pointer; letter-spacing: 0.01em; }
.bt-chip:hover { border-color: #c9a84c; color: #9a7b2c; }
.bt-chip.on { background: #c9a84c; border-color: #c9a84c; color: #fff; }
.sc .sc-slide[hidden] { display: none; }
.sc-plans .sc-cap b, .sc-plans .sc-cap i { color: #002244; }
.sc-plans .sc-cap span { color: #6b6b6b; }
.sc-plans .sc-tag { color: #002244; }
.sc-plans .sc-cap { background: #fff; }
.sc.one .sc-grid { grid-template-columns: minmax(0, 640px); }
.sc-slide.no-link { cursor: default; }
@media (max-width: 700px) {
  .bt-head { padding: 18px 1.1rem 18px; }
  .bt-facts { gap: 12px 22px; }
  .bt-fact b { font-size: 18px; }
  .bt-chips { gap: 8px; padding-bottom: 14px; overflow-x: auto; flex-wrap: nowrap; scrollbar-width: none; }
  .bt-chips::-webkit-scrollbar { display: none; }
  .bt-chip { white-space: nowrap; padding: 10px 13px; font-size: 12.5px; }
  .sc.one .sc-grid { grid-template-columns: 1fr; }
}
%s
/* bt:end */
</style>"""

JS = """<script>
(function () {
  // size buttons: show only the floor plans in that range in the plans square
  var bar = document.querySelector('.bt-chips'); if (!bar) return;
  function fits(k, s, ph) {
    if (k === 'all') return true; if (k === 'ph') return ph;
    if (k === 'lt500') return s > 0 && s < 500; if (k === '500') return s >= 500 && s < 700;
    if (k === '700') return s >= 700 && s < 1000; return s >= 1000;
  }
  bar.addEventListener('click', function (e) {
    var b = e.target.closest('.bt-chip'); if (!b) return;
    Array.prototype.forEach.call(bar.children, function (c) { c.classList.toggle('on', c === b); });
    var k = b.getAttribute('data-k');
    Array.prototype.forEach.call(document.querySelectorAll('.sc-plans .sc-slide'), function (s) {
      s.hidden = !fits(k, +s.getAttribute('data-sqft'), s.hasAttribute('data-ph'));
    });
    var t = document.querySelector('.sc-plans .sc-track');
    if (t) { t.scrollLeft = 0; t.dispatchEvent(new Event('scroll')); }
  });
})();
// a plan in the square opens that plan's own card (hand-built pages)
document.addEventListener('click', function (e) {
  var s = e.target.closest('.sc-plans .sc-slide[data-sel]'); if (!s) return;
  e.preventDefault();
  var c = document.querySelectorAll(s.getAttribute('data-sel'))[+s.getAttribute('data-i')]; if (c) c.click();
});
document.addEventListener('click', function (e) { if (e.target.closest('.sc-slide.no-link')) e.preventDefault(); });
</script>"""


def text(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t or ""))).strip()


def esc(t):
    return html.escape(t, quote=True)


def head_html(eyebrow, name, addr, badge="", desc="", facts=()):
    out = ['<!-- bt-head:start -->', '<header class="bt-head">']
    if badge:
        out.append('  <div class="bt-badge">%s</div>' % badge)
    out.append('  <div class="bt-eyebrow">%s</div>' % eyebrow)
    out.append('  <h1 class="bt-title">%s</h1>' % name)
    if addr:
        out.append('  <div class="bt-addr">%s</div>' % addr)
    if desc:
        out.append('  <p class="bt-desc">%s</p>' % desc)
    if facts:
        out.append('  <div class="bt-facts">%s</div>' % "".join(
            '<div class="bt-fact"><span>%s</span><b>%s</b></div>' % f for f in facts))
    out.append('</header>')
    out.append('<!-- bt-head:end -->')
    return "\n".join(out)


def blocks(src, cls):
    """Every <div class="cls" ...> block, matched by div depth: (index, html)."""
    out = []
    for m in re.finditer(r'<div class="%s"' % cls, src):
        i, depth = m.end(), 1
        while depth:
            o, c = src.find("<div", i), src.find("</div>", i)
            if o != -1 and o < c:
                depth, i = depth + 1, o + 4
            else:
                depth, i = depth - 1, c + 6
        out.append(src[m.start():i])
    return out


def pick(block, *classes):
    for c in classes:
        m = re.search(r'class="%s"[^>]*>(.*?)</(?:div|span|h\d|p)>' % c, block, re.S)
        if m and text(m.group(1)):
            return text(m.group(1))
    return ""


def sqft_of(*parts):
    for p in parts:
        m = re.search(r"([\d,]{3,6})\s*(?:sq\.?\s*ft|ft&sup2;|ft²|SF)", p or "")
        if m:
            return int(m.group(1).replace(",", ""))
    return 0


def plan_pic(block):
    pic = re.search(r"<picture>.*?</picture>", block, re.S)
    if pic:
        return re.sub(r'sizes="[^"]*"', 'sizes="(max-width: 700px) 100vw, 50vw"', pic.group(0))
    img = re.search(r"<img [^>]*>", block)
    return img.group(0) if img else ""


def plans_from(src, slug):
    """Each plan on the page as a square slide: (sqft, penthouse, html)."""
    out = []
    # rebuilt pages (and Alba): <figure class="plan is-open" ...>
    for m in re.finditer(r'<figure class="plan is-open"([^>]*)>(.*?)</figure>', src, re.S):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
        body = m.group(2)
        name, spec = html.unescape(a.get("data-name", "")), html.unescape(a.get("data-spec", ""))
        sq = sqft_of(spec, name)
        ph = "penthouse" in (a.get("data-type", "") + a.get("data-key", "") + name).lower()
        base, ws = a.get("data-base", ""), [int(w) for w in a.get("data-widths", "480,800").split(",") if w.strip().isdigit()]
        ws = [w for w in ws if w <= 1280] or ws[:1]
        pic = ('<picture><source type="image/avif" sizes="(max-width: 700px) 100vw, 50vw" srcset="%s">'
               '<source type="image/webp" sizes="(max-width: 700px) 100vw, 50vw" srcset="%s">'
               '<img src="%s.jpg" alt="%s floor plan" loading="lazy" decoding="async"></picture>') % (
            ", ".join("%s-%d.avif %dw" % (base, w, w) for w in ws),
            ", ".join("%s-%d.webp %dw" % (base, w, w) for w in ws), base, esc(name))
        price = re.search(r'class="plan-net">(.*?)</', body, re.S)
        price = text(price.group(1)) if price else "Price on request"
        sub = " &middot; ".join(esc(x.strip()) for x in spec.split("·") if "sq ft" not in x or "sq ft" not in name)
        out.append((sq, ph, '      <a class="sc-slide" href="#floor-plans" data-plan="%s" data-sqft="%d"%s>%s'
                    '<div class="sc-cap"><b>%s</b><span>%s</span><i>%s</i></div></a>' % (
                        a.get("id", "")[5:], sq, " data-ph" if ph else "", pic, esc(name), sub, esc(price))))
    # hand-built cards
    for cls in ("fp-card", "fp-row", "plan-card"):
        for i, c in enumerate(blocks(src, cls)):
            pic = plan_pic(c)
            if not pic:
                continue                           # "floor plan available on request": nothing to show
            name = pick(c, "fp-suite", "fp-name", "plan-name")
            typ = pick(c, "fp-type", "plan-specs")
            price = pick(c, "fp-price", "plan-price") or "Price on request"
            m = re.search(r'data-sqft="(\d+)"', c)
            sq = int(m.group(1)) if m else sqft_of(text(c))
            ph = cls == "plan-card" or "penthouse" in text(c).lower() or 'data-category="penthouse"' in c
            tag = pick(c, "fp-building-tag", "fp-label")
            if "penthouse" in typ.lower():
                tag = re.sub(r"\s*·\s*Penthouse$", "", tag)
            sub = " &middot; ".join(esc(x) for x in (tag, typ) if x)
            out.append((sq, ph, '      <a class="sc-slide" href="#" data-sel=".%s" data-i="%d" data-sqft="%d"%s>%s'
                        '<div class="sc-cap"><b>%s</b><span>%s</span><i>%s</i></div></a>' % (
                            cls, i, sq, " data-ph" if ph else "", pic, esc(name or "%s sq ft" % "{:,}".format(sq)), sub, esc(price))))
    seen, uniq = set(), []
    for x in out:
        k = re.search(r'data-plan="([^"]+)"', x[2])
        k = k.group(1) if k else x[2]
        if k not in seen:
            seen.add(k)
            uniq.append(x)
    out = uniq
    # medium sizes first, the way The Bedford's square opens
    sizes = sorted(s for s, _, _ in out if s)
    mid = sizes[len(sizes) // 2] if sizes else 0
    first = B.PROJECTS.get(slug, {}).get("showcase_first", [])
    def rank(x):
        m = re.search(r'data-plan="([^"]+)"', x[2])
        k = m.group(1) if m else ""
        return (first.index(k) if k in first else len(first), abs(x[0] - mid))
    return sorted(out, key=rank)


def photo_pic(f, alt):
    stem, ext = os.path.splitext(f)
    full = os.path.join(ROOT, "neighbourhoods", "images", stem)
    if os.path.exists(full + "-1200.avif"):
        return ('<picture><source type="image/avif" sizes="(max-width: 700px) 100vw, 50vw" srcset="%s%s-600.avif 600w, %s%s-1200.avif 1200w">'
                '<source type="image/webp" sizes="(max-width: 700px) 100vw, 50vw" srcset="%s%s-600.webp 600w, %s%s-1200.webp 1200w">'
                '<img src="%s%s" alt="%s" loading="lazy" decoding="async"></picture>') % (
            IMG, stem, IMG, stem, IMG, stem, IMG, stem, IMG, f, esc(alt))
    return '<img src="%s%s" alt="%s" loading="lazy" decoding="async">' % (IMG, f, esc(alt))


def photos_from(src, slug):
    """The building's pictures for the left square: [html]."""
    if slug in B.PROJECTS:
        return [B.picture(n, a, "(max-width: 700px) 100vw, 50vw", B.CARD_W).replace("\n      ", "")
                for n, a in B.PROJECTS[slug].get("gallery", [])]
    if slug == "alba":
        return [re.sub(r'sizes="[^"]*"', 'sizes="(max-width: 700px) 100vw, 50vw"', p)
                for p in re.findall(r'<figure class="car-slide"[^>]*>(<picture>.*?</picture>)', src, re.S)]
    cfg = HAND.get(slug, {})
    files = cfg.get("photos")
    if files == "page":
        # photos already on the page: galleries and the old hero, not floor plans or maps
        seen, files = set(), []
        for f in re.findall(r'(?:src|url\()=?["\']?\.\./neighbourhoods/images/([\w.-]+\.(?:jpg|jpeg|png))', src):
            if re.search(r"(fp-|-fp|plan|uce-\d|grand-\d|map|logo|info|brochure|-[0-9]{3,4}\.)", f) or f in seen:
                continue
            seen.add(f)
            files.append(f)
    return [photo_pic(f, "%s" % text(cfg.get("name", slug))) for f in (files or [])]


def squares(src, slug):
    plans = plans_from(src, slug)
    photos = photos_from(src, slug)
    if not plans and not photos:
        return ""
    chips = ['<button type="button" class="bt-chip on" data-k="all">All</button>']
    for k, label in RANGES:
        if any(in_range(k, s, ph) for s, ph, _ in plans):
            chips.append('<button type="button" class="bt-chip" data-k="%s">%s</button>' % (k, label))
    box = ('    <div class="sc-box %s">\n      %s<div class="sc-count">1 / %d</div><div class="sc-hint">Swipe for more &rsaquo;</div>\n'
           '      <div class="sc-track">\n%s\n      </div>\n'
           '      <button type="button" class="sc-nav sc-prev" aria-label="Previous">&lsaquo;</button>'
           '<button type="button" class="sc-nav sc-next" aria-label="Next">&rsaquo;</button>\n    </div>')
    out = ['<!-- bt-squares:start -->',
           '<section class="sc%s" aria-label="Photos and floor plans">' % ("" if photos and plans else " one")]
    if plans:
        out.append('  <div class="bt-chips">%s</div>' % "".join(chips))
    out.append('  <div class="sc-grid">')
    if photos:
        out.append(box % ("sc-photos", "", len(photos), "\n".join(
            '      <a class="sc-slide no-link" href="#">%s</a>' % p for p in photos)))
    if plans:
        out.append(box % ("sc-plans", '<div class="sc-tag">Floor plans &middot; tap to enlarge</div>', len(plans),
                          "\n".join(p for _, _, p in plans)))
    out.append('  </div>\n</section>')
    out.append(B.SHOWCASE_ASSETS + JS)
    out.append('<!-- bt-squares:end -->')
    return "\n".join(out)


def strip_old(src, head=True):
    if head:
        src = re.sub(r"\n?<!-- bt-head:start -->.*?<!-- bt-head:end -->\n?", "\n", src, flags=re.S)
    src = re.sub(r"\n<!-- bt-squares:start -->.*?<!-- bt-squares:end -->\n", "", src, flags=re.S)
    src = re.sub(r"<style>\n/\* bt:start.*?/\* bt:end \*/\n</style>\n?", "", src, flags=re.S)
    return src


def end_of_div(src, start):
    i, depth = src.index(">", start) + 1, 1
    while depth:
        o, c = src.find("<div", i), src.find("</div>", i)
        if o != -1 and o < c:
            depth, i = depth + 1, o + 4
        else:
            depth, i = depth - 1, c + 6
    return i


def page(path):
    slug = os.path.basename(path)[:-5]
    raw = open(path, encoding="utf-8").read()
    # a freshly generated page still has its hero; otherwise keep the header made last time
    src = strip_old(raw, head=slug not in B.PROJECTS or '<header class="hero' in raw)
    o = raw
    hide = ""
    if slug in B.PROJECTS:
        # generated page: the hero becomes the blue header; the facts bar stays right under it
        m = re.search(r'<header class="hero[^"]*">(.*?)</header>\n*', src, re.S)
        if m:
            h = m.group(1)
            g = lambda c: (re.search(r'class="%s[^"]*">(.*?)</(?:div|h1)>' % c, h, re.S) or re.search("()", "")).group(1).strip()
            src = src[:m.start()] + head_html(g("hero-builder"), g("hero-title"), g("hero-addr"), badge=g("hero-status")) + "\n\n" + src[m.end():]
        f = src.find('<div class="facts">')
        at = end_of_div(src, f) if f != -1 else src.index("<!-- bt-head:end -->") + len("<!-- bt-head:end -->")
    elif slug == "alba":
        f = src.index('<div class="facts">')
        src = src[:f] + head_html(**ALBA) + "\n" + src[f:]
        # one page title: the header's
        if True:
            src = re.sub(r"<h1(\s[^>]*)?>(.*?)</h1>",
                         lambda mm: mm.group(0) if "bt-title" in (mm.group(1) or "") else "<div%s>%s</div>" % (mm.group(1) or "", mm.group(2)),
                         src, flags=re.S)
        f = src.index('<div class="facts">')
        at = end_of_div(src, f)
    else:
        cfg = HAND[slug]
        hide = "%s { display: none !important; }" % cfg["hide"]
        n = src.index("</nav>") + len("</nav>")
        src = src[:n] + "\n" + head_html(cfg["eyebrow"], cfg["name"], cfg["addr"], cfg.get("badge", ""),
                                         cfg.get("desc", ""), cfg["facts"]) + src[n:]
        at = src.index("<!-- bt-head:end -->") + len("<!-- bt-head:end -->")
        # the hidden hero keeps its content in the file, but only the header carries the page title
        src = re.sub(r"<h1(\s[^>]*)?>(.*?)</h1>",
                     lambda mm: mm.group(0) if "bt-title" in (mm.group(1) or "") else "<div%s>%s</div>" % (mm.group(1) or "", mm.group(2)),
                     src, flags=re.S)
    src = src[:at] + "\n" + squares(src, slug) + "\n" + src[at:]
    src = src.replace("</head>", (CSS % hide) + "\n</head>", 1)
    if src != o:
        open(path, "w", encoding="utf-8").write(src)
    return slug


def run():
    done = []
    for path in sorted(glob.glob(os.path.join(ROOT, "buildings", "*.html"))):
        name = os.path.basename(path)
        if name in SKIP:
            continue
        slug = name[:-5]
        if slug not in B.PROJECTS and slug not in HAND and slug != "alba":
            continue
        done.append(page(path))
    print("building tops: %d pages" % len(done))


if __name__ == "__main__":
    run()
