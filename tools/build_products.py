#!/usr/bin/env python3
"""Bygger produktsidor och produktkort från data/products.json + data/produkter.csv.
Ingen nätverksanvändning. Körs efter tools/sync_products.py (eller för sig).

Gör tre saker:
 1. Skriver /produkt/<slug>/index.html för varje aktiv produkt som går att köpa
 2. Lägger produktkorten på /eteriska-oljor/ (mellan markörerna PRODUKTER-START/SLUT)
 3. Skriver data/lankrapport.csv (alla affiliatelänkar med sida och epi-kod)
Produkter utan verifierad länk, slut i lager eller saknade i feeden visas inte.
"""
import csv, json, os, re, html, sys, datetime, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
BASE = 'https://bastuboden.se'
E = html.escape
snap = json.load(open('data/products.json', encoding='utf-8'))
ITEMS = snap['items']
CHECKED = snap['updated']
KATEGORI_URL = '/eteriska-oljor/'


def sv_date(d):
    y, m, dd = d.split('-')
    mån = ['januari', 'februari', 'mars', 'april', 'maj', 'juni', 'juli', 'augusti', 'september', 'oktober', 'november', 'december']
    return '%d %s %s' % (int(dd), mån[int(m) - 1], y)


def kr(x):
    return ('%d' % x if float(x).is_integer() else ('%.2f' % x).replace('.', ',')) + ' kr'


def with_epi(link, code):
    u = urllib.parse.urlsplit(link)
    q = [(k, v) for k, v in urllib.parse.parse_qsl(u.query, keep_blank_values=True) if k != 'epi']
    q.append(('epi', code))
    return urllib.parse.urlunsplit((u.scheme, u.netloc, u.path, urllib.parse.urlencode(q), u.fragment))


def img_of(it):
    return it.get('image') or it.get('image_url') or ''


def abs_img(src):
    return src if src.startswith('http') else BASE + src


rows = list(csv.DictReader(open('data/produkter.csv', encoding='utf-8-sig', newline=''), delimiter=';'))
products = []
for r in rows:
    if r['aktiv'].strip().lower() != 'ja':
        continue
    vs = []
    for i in [x.strip() for x in r['ids'].split('|') if x.strip()]:
        it = ITEMS.get(i)
        if not it or it.get('missing') or it.get('availability') != 'in_stock' or not it.get('link'):
            continue
        vs.append(dict(id=i, **it))
    if not vs:
        print('Visas inte (ingen köpbar variant):', r['slug'])
        continue
    vs.sort(key=lambda v: v['price'])
    products.append(dict(r, variants=vs))

page_tpl_src = open('index.html', encoding='utf-8').read()
HEAD_AFTER = '<script>document.documentElement.classList.add'
top = page_tpl_src[page_tpl_src.index(HEAD_AFTER):page_tpl_src.index('<main id="main">')]
foot = page_tpl_src[page_tpl_src.index('</main>'):]
top = re.sub(r' aria-current="page"', '', top)
top = top.replace('<a href="/eteriska-oljor/">Handla</a>', '<a href="/eteriska-oljor/" aria-current="page">Handla</a>', 1)

SAFETY = ('<p>Blanda alltid oljan med vatten och häll aldrig outspädd olja direkt på stenarna. Börja med ett par droppar i en skopa vatten och kasta lite i taget. '
          'Följ alltid anvisningen på flaskan. Dofter kan irritera känsliga personer, så fråga de andra i bastun först. Förvara oljor oåtkomligt för barn och husdjur. '
          'Läs mer i guiden <a href="/bastubloggen/eteriska-oljor-i-bastun/">eteriska oljor i bastun</a>.</p>')


def jsonld(o):
    return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + '</script>'


def card(p):
    v = p['variants'][0]
    src = img_of(v)
    pr = ('från ' if len(p['variants']) > 1 else '') + kr(v['price'])
    return ('<a class="card" href="/produkt/%s/"><img class="media r-1x1" src="%s" alt="%s" width="400" height="400" loading="lazy">'
            '<span class="card-name">%s</span><span class="card-price">%s</span></a>') % (p['slug'], E(src), E(p['namn']), E(p['namn']), pr)


def page(p, others):
    s, namn = p['slug'], p['namn']
    url = '/produkt/%s/' % s
    vs = p['variants']
    v0 = vs[0]
    src = img_of(v0)
    code = 'bb-produkt-' + s
    desc = p['ingress'].rstrip('.') + '. Köp hos Svenskt Kosttillskott.'
    ttl = namn + ' – Bastuboden'
    rows_html = ''
    for v in vs:
        label = v['size'] or 'Paket'
        link = with_epi(v['link'], code)
        rows_html += ('<div class="buy-row" style="justify-content:space-between;gap:16px;margin-bottom:10px"><span><strong>%s</strong> · %s</span>'
                      '<a class="btn btn-primary" href="%s" target="_blank" rel="sponsored noopener">Köp hos Svenskt Kosttillskott ↗</a></div>') % (E(label), kr(v['price']), E(link))
    schema = {'@context': 'https://schema.org', '@type': 'Product', 'name': namn, 'image': [abs_img(src)], 'description': p['ingress'],
              'category': 'Eteriska oljor', 'brand': {'@type': 'Brand', 'name': v0.get('brand') or 'Healthwell PURE'}, 'url': BASE + url}
    crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Hem', 'item': BASE + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'Eteriska oljor', 'item': BASE + KATEGORI_URL},
        {'@type': 'ListItem', 'position': 3, 'name': namn}]}
    head = ('<!doctype html>\n<html lang="sv">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n<link rel="canonical" href="%s">\n<meta name="robots" content="index, follow, max-image-preview:large">\n'
            '<meta property="og:locale" content="sv_SE"><meta property="og:site_name" content="Bastuboden"><meta property="og:type" content="website">\n'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">\n<meta property="og:image" content="%s">\n'
            '<meta name="twitter:card" content="summary_large_image">\n<meta name="theme-color" content="#2E4A3B"><link rel="icon" href="/favicon.svg" type="image/svg+xml">\n%s\n%s\n') % (
        E(ttl), E(desc), BASE + url, E(ttl), E(desc), BASE + url, E(abs_img(src)), jsonld(schema), jsonld(crumbs))
    body = '''<main id="main">
  <nav class="crumbs" aria-label="Brödsmulor">
    <ol><li><a href="/">Hem</a></li><li><a href="/eteriska-oljor/">Eteriska oljor</a></li><li aria-current="page">%(namn)s</li></ol>
  </nav>

  <div class="product">
    <div class="gallery">
      <img class="media r-1x1" style="max-width:480px;margin-inline:auto" src="%(src)s" alt="%(alt)s" width="400" height="400">
    </div>

    <div class="buy">
      <div class="buy-head">
        <a class="eyebrow" href="/eteriska-oljor/">Eteriska oljor</a>
        <h1>%(namn)s</h1>
        <p class="price">%(pris)s</p>
        <p class="tax-note">Pris hos butiken, kontrollerat %(datum)s. Det kan ändras. Frakt och villkor ser du hos butiken.</p>
      </div>
      <p class="buy-desc">%(ingress)s</p>

      %(rows)s
      <p class="tax-note">Länkarna går till Svenskt Kosttillskott. De är <a href="/sa-finansieras-bastuboden/">affiliate-länkar</a>: vi kan få en provision om du köper, utan extra kostnad för dig.</p>

      <div class="accordion">
        <details open data-mobile-closed><summary>Beskrivning</summary><div class="acc-body"><p>%(text)s</p></div></details>
        <details><summary>Så använder du bastuolja</summary><div class="acc-body">%(safety)s</div></details>
        <details><summary>Fakta</summary><div class="acc-body"><p>Märke: %(brand)s. Säljs av Svenskt Kosttillskott. Uppgifter om innehåll, ursprung och varningar hittar du på flaskan och hos butiken. Butiken ger inga särskilda anvisningar för bastu, så håll dig till de allmänna råden ovan.</p></div></details>
      </div>
    </div>
  </div>

  <section class="section section-panel">
    <div class="section-head"><h2>Du kanske också gillar</h2></div>
    <div class="grid grid-products">
      %(others)s
    </div>
  </section>
''' % dict(namn=E(namn), src=E(src), alt=E(namn + ' – flaska'), pris=('från ' if len(vs) > 1 else '') + kr(v0['price']), datum=sv_date(CHECKED),
           ingress=E(p['ingress']), rows=rows_html, text=E(p['text']), safety=SAFETY, brand=E(v0.get('brand') or 'Healthwell PURE'), others=''.join(card(o) for o in others))
    return head + top + body + foot


slugs = [p['slug'] for p in products]
for idx, p in enumerate(products):
    others = [o for o in products if o['slug'] != p['slug']]
    # fyra närliggande i listan
    pos = [o['slug'] for o in products].index(p['slug'])
    others = (products[pos + 1:] + products[:pos])[:4]
    d = 'produkt/%s' % p['slug']
    os.makedirs(d, exist_ok=True)
    open(d + '/index.html', 'w', encoding='utf-8').write(page(p, others))

# tidigare genererade sidor som inte längre ska finnas (inaktiva/slut) tas inte bort automatiskt,
# men markeras i utskriften så att du kan avgöra själv
all_slugs = [r['slug'] for r in rows]
gen_marker = '<meta name="robots" content="index, follow, max-image-preview:large">'
for r in rows:
    f = 'produkt/%s/index.html' % r['slug']
    if r['slug'] not in slugs and os.path.exists(f):
        print('OBS: sidan finns kvar men produkten är inte köpbar just nu:', f)

# kategorisidan
cat = open('eteriska-oljor/index.html', encoding='utf-8').read()
block = '<!--PRODUKTER-START-->\n        ' + '\n        '.join(card(p) for p in products) + '\n        <!--PRODUKTER-SLUT-->'
if '<!--PRODUKTER-START-->' in cat:
    cat = re.sub(r'<!--PRODUKTER-START-->.*?<!--PRODUKTER-SLUT-->', lambda m: block, cat, flags=re.S)
else:
    cat = cat.replace('<div class="grid grid-products">\n', '<div class="grid grid-products">\n        ' + block + '\n', 1)
grid = re.search(r'<div class="grid grid-products">(.*?)</div>\s*</div>\s*</div>', cat, re.S)
n = len(re.findall(r'<a class="card"', grid.group(1))) if grid else len(products)
cat = re.sub(r'<p class="muted">\d+ produkter</p>', '<p class="muted">%d produkter</p>' % n, cat, count=1)
open('eteriska-oljor/index.html', 'w', encoding='utf-8').write(cat)

# startsidan: utvalda produkter
FEATURED = ['pure-bastupaket', 'pure-eukalyptusolja-eko', 'pure-tallbarrsolja-eko', 'pure-lavendelolja-eko']
byslug = {p['slug']: p for p in products}
feat = [byslug[x] for x in FEATURED if x in byslug]
home = open('index.html', encoding='utf-8').read()
if '<!--UTVALDA-START-->' in home and feat:
    hb = '<!--UTVALDA-START-->\n      ' + '\n      '.join(card(p) for p in feat) + '\n      <!--UTVALDA-SLUT-->'
    home = re.sub(r'<!--UTVALDA-START-->.*?<!--UTVALDA-SLUT-->', lambda m: hb, home, flags=re.S)
    open('index.html', 'w', encoding='utf-8').write(home)

# länkrapport
with open('data/lankrapport.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['sida', 'produkt', 'variant', 'pris', 'lager', 'epi', 'lank', 'kontrollerad'])
    for p in products:
        for v in p['variants']:
            code = 'bb-produkt-' + p['slug']
            w.writerow([BASE + '/produkt/%s/' % p['slug'], p['namn'], v['size'] or 'Paket', v['price'], v['availability'], code, with_epi(v['link'], code), CHECKED])

# lista för sitemap (läses av build.py)
json.dump(['/produkt/%s/' % s for s in slugs], open('data/aktiva-produktsidor.json', 'w'), indent=0)
print('Klart: %d produktsidor, %d kort på kategorisidan.' % (len(products), len(products)))
