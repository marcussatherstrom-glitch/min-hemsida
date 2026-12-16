"""Gemensam logik för Bast Sauna-produkter (synk + bygge).

Feeden (Adtraction, Google-format) innehåller varianter (färg m.m.). Här grupperas varianterna
per produkt (Shopify-handle i länken) och varje produkt får en kategori.
Egna val och undantag läggs i data/bastsauna.csv (kolumner: handle;kategori;slug;namn;ingress;aktiv).
"""
import csv, os, re, urllib.parse

CATEGORIES = {
    'bastutalt': dict(url='/bastutalt/', name='Bastutält'),
    'bastumossor': dict(url='/bastumossor/', name='Bastumössor'),
    'bastuhanddukar': dict(url='/bastuhanddukar/', name='Bastuhanddukar'),
    'bastukladder': dict(url='/bastuklader/', name='Bastukläder'),
    'bastutermometrar': dict(url='/bastutermometrar/', name='Bastutermometrar'),
    'eteriska-oljor': dict(url='/eteriska-oljor/', name='Eteriska oljor'),
    'bastustavor-skopor': dict(url='/bastustavor-skopor/', name='Bastustävor & skopor'),
    'sauna-ice': dict(url='/sauna-ice/', name='Sauna Ice'),
}
TENT_RE = re.compile(r'^(naver|bjork|lov|stam|kub)(-|$)')
SPARE_RE = re.compile(r'vaska|vaderskydd|kamin|golv|stenkorg|rep-|reserv|markspik|stormlin|metallhus|lagning|hink|skopa|handsk|matta|bank')
ACC_RE = re.compile(r'kamin|vaska|vaderskydd|metallgolv|stenkorg')
SIZE_EXCLUDE = 150  # reservdelar under 150 kr får ingen egen sida


def handle_of(link):
    s = link
    for _ in range(3):
        s = urllib.parse.unquote(s)
    m = re.search(r'/products/([^/?&#\s]+)', s)
    return m.group(1).lower() if m else ''


def read_overrides():
    out = {}
    p = 'data/bastsauna.csv'
    if os.path.exists(p):
        for r in csv.DictReader(open(p, encoding='utf-8-sig', newline=''), delimiter=';'):
            h = (r.get('handle') or '').strip().lower()
            if h and not h.startswith('#'):
                out[h] = r
    return out


def classify(handle, price):
    """(kategori, är_tillbehör) eller (None, False)."""
    if re.match(r'^(naver|bjork|lov|stam|kub)-(talt|basic|plus|premium|deluxe)(-|$)', handle):
        return 'bastutalt', False
    if 'frost' in handle or 'reserv' in handle:
        return None, False
    if re.search(r'kamin|vaska|vaderskydd|golv|stenkorg|kladhangare', handle) and price >= SIZE_EXCLUDE:
        return 'bastutalt', True
    return None, False


def slugify(s):
    s = s.lower()
    for a, b in (('å', 'a'), ('ä', 'a'), ('ö', 'o'), ('é', 'e')):
        s = s.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def split_name(titles):
    """Gemensamt namn + variantetiketter ur titlar av typen 'Björk - Tält - Svart'."""
    parts = [[x.strip() for x in re.split(r'\s[-–]\s', t) if x.strip()] for t in titles]
    if len(parts) == 1:
        return titles[0].strip(), ['']
    k = 0
    while all(len(p) > k for p in parts) and len({p[k] for p in parts}) == 1:
        k += 1
    if k == 0:
        return titles[0].strip(), [t for t in titles]
    return ' – '.join(parts[0][:k]), [' – '.join(p[k:]) for p in parts]


def group_products(items):
    """items: dict id -> feeddata. Returnerar lista av produkter (dict)."""
    ov = read_overrides()
    groups = {}
    for i, it in items.items():
        h = it.get('handle') or handle_of(it.get('link', ''))
        if not h:
            continue
        o = ov.get(h)
        if o and (o.get('aktiv') or 'ja').strip().lower() == 'nej':
            continue
        cat, acc = classify(h, it.get('price', 0))
        if o and o.get('kategori', '').strip():
            cat = o['kategori'].strip()
            acc = cat.endswith('+')   # 'bastutalt+' = tillbehör
            cat = cat.rstrip('+')
        if not cat:
            continue
        groups.setdefault(h, dict(handle=h, cat=cat, acc=acc, ov=o or {}, variants=[]))['variants'].append(dict(id=i, **it))
    prods = []
    used = set()
    for h, g in groups.items():
        vs = g['variants']
        name, labels = split_name([v['title'] for v in vs])
        for v, l in zip(vs, labels):
            v['label'] = l
        if g['ov'].get('namn', '').strip():
            name = g['ov']['namn'].strip()
        slug = (g['ov'].get('slug') or '').strip() or slugify(name)
        base, n = slug, 2
        while slug in used:
            slug = '%s-%d' % (base, n)
            n += 1
        used.add(slug)
        vs.sort(key=lambda v: (v.get('availability') != 'in_stock', v.get('price', 0)))
        g.update(name=name, slug=slug, ingress=(g['ov'].get('ingress') or '').strip())
        prods.append(g)
    prods.sort(key=lambda p: (p['acc'], min(v['price'] for v in p['variants'] if v.get('price')) if p['cat'] == 'bastutalt' else 0, p['name']))
    return prods

# produkter som ska visas i ytterligare en kategori (slug -> kategorinyckel)
ALSO = {'hink-och-skopa': 'bastustavor-skopor'}
