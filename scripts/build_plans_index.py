#!/usr/bin/env python3
"""
Build js/plans-index.json from the floor-plan browser pages.

    python3 scripts/build_plans_index.py

The browsers in pages/ are the source of truth for plan data; this pulls each
card's facts into one compact index so the homepage can run a live filter
without shipping 240 cards of markup.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = ["pages/under-1800k.html", "pages/1500-to-6000-sqft.html"]

HOOD = {}
for hood, blds in {
    'Liberty Village': ['XO2', '8 Temple', '8 Temple · Combo'],
    'Pickering GO': ['Universal City East', 'The Grand'],
    'Dixie & Lakeshore': ['Exhale Residences'],
    'Yonge & Eglinton': ['AKRA'],
    'Yorkville': ['11 Yorkville', '50 Scollard', 'The Bedford'],
    'Forest Hill': ['South Forest Hill'],
    'CN Tower': ['101 Spadina', 'The Well', 'Concord Canada House', 'King Toronto',
                 'King Toronto Penthouse'],
    'Toronto Waterfront East': ['Aqualuna'],
    'Square One': ['Alba'],
}.items():
    for b in blds:
        HOOD[b] = hood

PAGE = {
    'XO2': 'buildings/xo2.html', '8 Temple': 'buildings/8-temple.html',
    'Universal City East': 'buildings/universal-city-east.html',
    'The Grand': 'buildings/the-grand.html', 'Exhale Residences': 'buildings/exhale.html',
    'AKRA': 'buildings/akra.html', 'South Forest Hill': 'buildings/south-forest-hill.html',
    '101 Spadina': 'buildings/101-spadina.html', 'The Well': 'buildings/the-well.html',
    'Concord Canada House': 'buildings/concord-canada-house.html',
    'King Toronto': 'buildings/king-toronto.html',
    'King Toronto Penthouse': 'buildings/king-toronto-penthouse.html',
    '11 Yorkville': 'buildings/11-yorkville.html', '50 Scollard': 'buildings/50-scollard.html',
    'The Bedford': 'buildings/the-bedford.html', 'Aqualuna': 'buildings/aqualuna.html',
    '8 Temple · Combo': 'buildings/8-temple.html', 'Alba': 'buildings/alba.html',
}

CARD = re.compile(
    r'<div class="fp-card"[^>]*?data-building="(?P<b>[^"]*)"[^>]*?'
    r'data-closing="(?P<c>[^"]*)"[^>]*?data-sqft="(?P<s>[^"]*)"[^>]*?'
    r'data-price="(?P<p>[^"]*)"[^>]*?>(?P<body>.*?)(?=<div class="fp-card"|</div>\s*</div>\s*</(?:section|div)>)',
    re.S)

def pick(body, cls):
    m = re.search(r'class="%s"[^>]*>(.*?)</' % cls, body, re.S)
    return re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else ''

def unesc(t):
    for a, b in [('&amp;', '&'), ('&middot;', '·'), ('&ndash;', '–'), ('&mdash;', '—'),
                 ('&rsquo;', '’'), ('&nbsp;', ' '), ('&amp;', '&')]:
        t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()

seen, plans = set(), []
for rel in SRC:
    html = open(os.path.join(ROOT, rel), encoding='utf-8').read()
    for m in CARD.finditer(html):
        b, body = unesc(m.group('b')), m.group('body')
        suite = unesc(pick(body, 'fp-suite'))
        sqft = int(m.group('s') or 0)
        img0 = re.search(r'<img src="([^"]+)"', body)
        # plans of the same size share a name now, so the drawing tells them apart
        key = (b, suite, sqft, img0.group(1) if img0 else '')
        if key in seen or not suite:
            continue
        seen.add(key)
        # HST state. The "Net of HST rebate" label is reliable (every one of those
        # is at or under $1.49M). "Contact for HST calculation" is used as a blanket
        # on the large-plan page — it tags an $18M penthouse — so above $1.5M the
        # $1.8M cutoff the site states on the homepage decides it instead.
        price = int(m.group('p') or 0)
        if 'Net of HST rebate' in body:
            hst = 2                       # full rebate, net price shown
        elif price and price < 1800000:
            hst = 1                       # phased rebate, needs a calculation
        else:
            hst = 0                       # over $1.8M, or no price published
        img = re.search(r'<img src="\.\./([^"]+)"', body)
        ipath = img.group(1) if img else ''
        stem = re.sub(r'\.(jpg|jpeg|png)$', '', ipath)
        has600 = bool(stem) and os.path.exists(os.path.join(ROOT, stem + '-600.avif'))
        plans.append({
            'b': b, 'h': HOOD.get(b, ''), 'n': suite,
            't': unesc(pick(body, 'fp-type')),
            's': sqft, 'p': int(m.group('p') or 0),
            'c': m.group('c'),
            'img': ipath, 'v': 1 if has600 else 0, 'hst': hst,
            'u': PAGE.get(b, ''),
        })


# The Exhale townhomes now have their own page (exhale-towns, added below);
# drop the old copies from the browser pages so they don't show twice.
plans = [x for x in plans if not (x['b'] == 'Exhale Residences' and 'Townhome' in x['n'])]

# ---- Newer generated town pages (South Banks style): pull their plans in too.
TOWNS = {   # page slug -> neighbourhood
    'south-banks': 'Dixie & Lakeshore', 'westshore-long-branch': 'Dixie & Lakeshore',
    'exhale-towns': 'Dixie & Lakeshore', 'aura-lakeview-towns': 'Dixie & Lakeshore',
    'pier-house-towns': 'Dixie & Lakeshore',
    # condo buildings rebuilt from the builder's floor plan book (South Banks style)
    '50-scollard': 'Yorkville',
    '101-spadina': 'CN Tower',
    'akra': 'Yonge & Eglinton',
    'xo2': 'Liberty Village',
    'south-forest-hill': 'Forest Hill',
    'aqualuna': 'Toronto Waterfront East',
    'the-bedford': 'Yorkville',
    'q-tower': 'CN Tower',
    # hand-built page whose plan cards use the same <figure class="plan is-open"> markup
    'alba': 'Square One',
}
CONDOS = {'50-scollard', '101-spadina', 'akra', 'xo2', 'south-forest-hill', 'aqualuna', 'the-bedford', 'q-tower', 'alba'}
FIG = re.compile(r'<figure class="plan is-open" id="plan-(?P<id>[^"]+)"[^>]*?data-base="(?P<base>[^"]+)"'
                 r'[^>]*?data-name="(?P<name>[^"]*)" data-spec="(?P<spec>[^"]*)">(?P<body>.*?)</figure>', re.S)
_rebuilt = {re.sub(r'\.html$', '', v.split('/')[-1]) for v in PAGE.values()} & set(TOWNS)
plans = [x for x in plans if re.sub(r'\.html$', '', x['u'].split('/')[-1]) not in _rebuilt]
for slug, hood in TOWNS.items():
    path = os.path.join(ROOT, 'buildings', slug + '.html')
    if not os.path.exists(path):
        continue
    html = open(path, encoding='utf-8').read()
    name = unesc(re.sub(r'<[^>]+>', '', re.search(r'<title>(.*?)</title>', html, re.S).group(1)).split('|')[0].split('&mdash;')[0].strip())
    occ = re.search(r'Occupancy</div><div class="fact-val">([^<]*)', html)
    year = re.search(r'(20\d\d)', occ.group(1)) if occ else None
    for m in FIG.finditer(html):
        spec = unesc(m.group('spec'))
        sq = re.search(r'([\d,]+) sq ft', spec) or re.search(r'([\d,]+) sq ft', unesc(m.group('name')))
        price = re.search(r'class="plan-net">(?:[Ff]rom )?\$([\d,]+)', m.group('body'))
        if not sq or not price:
            continue
        bits = [x.strip() for x in spec.split('·')]
        plans.append({
            'b': name, 'h': hood, 'n': unesc(m.group('name')),
            't': ('' if slug in CONDOS else 'Townhome · ') + ' · '.join([x for x in bits if 'sq ft' not in x][:2]),
            's': int(sq.group(1).replace(',', '')), 'p': int(price.group(1).replace(',', '')),
            'c': year.group(1) if year else '',
            'img': 'buildings/' + m.group('base'), 'v': 2,
            'hst': 2 if 'net of HST rebate' in m.group('body') else (1 if int(price.group(1).replace(',', '')) < 1800000 else 0),
            'u': 'buildings/%s.html?plan=%s' % (slug, m.group('id')),
        })

# ---- Deep links: send each card to its exact plan, not just the building page.
_pages = {}
def page_ids(u):
    if u not in _pages:
        html = open(os.path.join(ROOT, u), encoding='utf-8').read()
        by_img, by_sq = {}, {}
        for m in re.finditer(r'<div class="fp-(?:card|row)"[^>]*?data-sqft="(\d*)"[^>]*?openModal\(\'([^\']+)\'\)(?=(.{0,1500}))', html, re.S):
            im = re.search(r'images/([\w.-]+?)(?:-\d+)?\.(?:avif|webp|jpg|jpeg|png)', m.group(3))
            if im: by_img.setdefault(im.group(1), m.group(2))
            by_sq.setdefault(m.group(1), []).append(m.group(2))
        for m in re.finditer(r'<figure class="plan is-open" id="plan-([^"]+)"[^>]*?data-base="[^"]*/([^"/]+)"[^>]*?(\d[\d,]*) sq ft"', html):
            by_img.setdefault(m.group(2), m.group(1))
            by_sq.setdefault(m.group(3).replace(',', ''), []).append(m.group(1))
        _pages[u] = (by_img, by_sq)
    return _pages[u]

linked = 0
for x in plans:
    if not x['u'] or '?plan=' in x['u']:
        linked += '?plan=' in x['u']
        continue
    by_img, by_sq = page_ids(x['u'])
    stem = os.path.splitext(os.path.basename(x['img']))[0]
    pid = by_img.get(stem)
    if not pid and len(by_sq.get(str(x['s']), [])) == 1:
        pid = by_sq[str(x['s'])][0]
    if pid:
        x['u'] += '?plan=' + pid
        linked += 1
print('deep-linked %d of %d plans' % (linked, len(plans)))

# hidden for now (see HIDDEN in build_town_pages.py)
HIDDEN = {'50-scollard', 'xo2'}
plans = [x for x in plans if re.sub(r'\.html.*$', '', x['u'].split('/')[-1]) not in HIDDEN]

plans.sort(key=lambda x: (x['h'], x['b'], x['s']))
out = os.path.join(ROOT, 'js', 'plans-index.json')
json.dump(plans, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('%d plans -> js/plans-index.json (%.0f KB)' % (len(plans), os.path.getsize(out) / 1024))
hoods = {}
for p in plans:
    hoods[p['h'] or '(unmapped)'] = hoods.get(p['h'] or '(unmapped)', 0) + 1
for k, v in sorted(hoods.items(), key=lambda kv: -kv[1]):
    print('  %-20s %3d' % (k, v))
missing = sorted({p['b'] for p in plans if not p['u']})
if missing:
    print('  no building page:', ', '.join(missing))

# the homepage's projects and floor plans squares are built from this index
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sync_listings
sync_listings.homepage()
