#!/usr/bin/env python3
"""Bygger produktsidor och kategoriavsnitt för Bast Sauna från data/bastsauna-feed.json.
Ingen nätverksanvändning. Körs efter tools/sync_bastsauna.py (eller för sig).

 1. Skriver /produkt/<slug>/index.html för varje produkt
 2. Fyller kategorisidorna (/bastutalt/, /bastumossor/, /bastuhanddukar/) mellan markörerna BS-START/BS-SLUT
    och gör dem indexerbara när de har produkter
 3. Skriver data/aktiva-produktsidor-bs.json, data/lankrapport-bs.csv och kompletterar sitemap.xml
"""
import csv, json, os, re, sys, html, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from bs_common import CATEGORIES, group_products, ALSO

BASE = 'https://bastuboden.se'
E = html.escape
STORE = 'Bast Sauna'
if not os.path.exists('data/bastsauna-feed.json'):
    print('Ingen data/bastsauna-feed.json ännu. Inget att bygga.')
    sys.exit(0)
snap = json.load(open('data/bastsauna-feed.json', encoding='utf-8'))
CHECKED = snap['updated']


def sv_date(d):
    y, m, dd = d.split('-')
    mån = ['januari', 'februari', 'mars', 'april', 'maj', 'juni', 'juli', 'augusti', 'september', 'oktober', 'november', 'december']
    return '%d %s %s' % (int(dd), mån[int(m) - 1], y)


def kr(x):
    s = ('{:,.0f}'.format(x) if float(x).is_integer() else '{:,.2f}'.format(x)).replace(',', ' ').replace('.', ',')
    return s + ' kr'


def with_epi(link, code):
    u = urllib.parse.urlsplit(link)
    q = [(k, v) for k, v in urllib.parse.parse_qsl(u.query, keep_blank_values=True) if k != 'epi']
    q.append(('epi', code))
    return urllib.parse.urlunsplit((u.scheme, u.netloc, u.path, urllib.parse.urlencode(q), u.fragment))


def abs_img(src):
    return src if src.startswith('http') else BASE + src


def jsonld(o):
    return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + '</script>'


prods = [p for p in group_products(snap['items']) if any(v.get('link') and v.get('price') for v in p['variants']) and any(v.get('image') or v.get('image_url') for v in p['variants'])]
for p in prods:
    p['variants'] = [v for v in p['variants'] if v.get('link') and v.get('price')]
    p['in_stock'] = any(v['availability'] == 'in_stock' for v in p['variants'])
    lead = next((v for v in p['variants'] if v['availability'] == 'in_stock' and v.get('image')), None) or next((v for v in p['variants'] if v.get('image')), p['variants'][0])
    p['img'] = lead.get('image') or lead.get('image_url') or ''
    p['price'] = min(v['price'] for v in p['variants'])
    p['regular'] = next((v['regular_price'] for v in p['variants'] if v['price'] == p['price'] and v.get('regular_price')), None)
    p['desc'] = next((v['description'] for v in p['variants'] if v.get('description')), '')
    p['brand'] = p['variants'][0].get('brand') or STORE

idx = open('index.html', encoding='utf-8').read()
top = idx[idx.index('<script>document.documentElement.classList.add'):idx.index('<main id="main">')]
foot = idx[idx.index('</main>'):]
top = re.sub(r' aria-current="page"', '', top)

ADVICE = {
    'bastutalt': ('<p>Välj tält efter hur många ni brukar vara och om det ska stå uppe hela tiden eller packas ihop. Läs våra guider: '
                  '<a href="/bastubloggen/varfor-bastutalt/">varför bastutält</a>, <a href="/bastubloggen/var-anvanda-bastutalt/">var du kan använda ett bastutält</a> och '
                  '<a href="/bastubloggen/bastutalt-eller-vanlig-bastu/">bastutält eller vanlig bastu</a>.</p>'
                  '<p>Ett vedeldat tält kräver försiktighet: följ tillverkarens anvisningar, se till att ventilationen fungerar och kolla om det råder eldningsförbud där du är.</p>'),
    'bastumossor': '<p>Läs mer om hur en bastumössa fungerar i guiden <a href="/bastubloggen/bastumossa-bastuhatt/">bastumössa och bastuhatt</a>.</p>',
    'bastuhanddukar': '<p>Läs mer i guiden <a href="/bastubloggen/valja-bastuhandduk/">så väljer du bastuhandduk</a> och på sidan om <a href="/bastuhanddukar/">bastuhanddukar</a>.</p>',
    'bastukladder': '<p>Läs mer i guiden <a href="/bastubloggen/material-bastuklader/">vilket material som är bäst för bastukläder</a> och på sidan om <a href="/bastuklader/">bastukläder</a>.</p>',
    'bastutermometrar': '<p>Läs mer i guiderna <a href="/bastubloggen/valja-vattentermometer/">vattentermometer för kallbad</a> och <a href="/bastubloggen/hur-varm-ska-en-bastu-vara/">hur varm ska en bastu vara</a>.</p>',
    'eteriska-oljor': '<p>Läs mer i guiderna <a href="/bastubloggen/dofter-i-bastun/">dofter i bastun</a> och <a href="/bastubloggen/eteriska-oljor-i-bastun/">eteriska oljor i bastun</a>. Använd doft sparsamt och rådfråga läkare vid graviditet, astma eller allergi.</p>',
    'sauna-ice': '<p>Mentol är en stark doft: börja med mycket lite. Läs <a href="/bastubloggen/vad-ar-sauna-ice/">vad Sauna Ice är</a> och <a href="/bastubloggen/sa-anvander-du-mentolkristaller-i-bastun/">så använder du mentolkristaller</a>. Är du gravid, allergisk mot mentol eller har astma, rådfråga läkare först.</p>',
}
TAIL_NOTE = {'bastutalt': 'Bastutält', 'bastumossor': 'Bastumössor', 'bastuhanddukar': 'Bastuhanddukar'}


def card(p):
    tag = '' if p['in_stock'] else '<span class="muted" style="font-size:13px">Slut i lager just nu</span>'
    pr = ('från ' if len(p['variants']) > 1 and len({v['price'] for v in p['variants']}) > 1 else '') + kr(p['price'])
    return ('<a class="card" href="/produkt/%s/"><img class="media r-1x1" src="%s" alt="%s" width="400" height="400" loading="lazy">'
            '<span class="card-name">%s</span><span class="card-price">%s</span>%s</a>') % (p['slug'], E(p['img']), E(p['name']), E(p['name']), pr, tag)


def page(p, others):
    cat = CATEGORIES[p['cat']]
    namn, s = p['name'], p['slug']
    url = '/produkt/%s/' % s
    code = 'bb-produkt-' + s
    n_ing = (p['ingress'] or '').strip() or ('%s från %s. Se pris, varianter och köp hos butiken.' % (namn, STORE))
    ttl = '%s – %s | Bastuboden' % (namn, cat['name'])
    rows = ''
    for v in p['variants']:
        label = v['label'] or v.get('color') or v.get('size') or ''
        label_html = '<strong>%s</strong> · ' % E(label) if label else ''
        if v['availability'] == 'in_stock':
            btn = '<a class="btn btn-primary" href="%s" target="_blank" rel="sponsored noopener">Köp hos %s ↗</a>' % (E(with_epi(v['link'], code)), STORE)
        else:
            btn = '<a class="btn" href="%s" target="_blank" rel="sponsored noopener">Se hos %s ↗</a>' % (E(with_epi(v['link'], code)), STORE)
        stock = '' if v['availability'] == 'in_stock' else ' <span class="muted">(slut i lager just nu)</span>'
        rows += '<div class="buy-row" style="justify-content:space-between;gap:16px;margin-bottom:10px"><span>%s%s%s</span>%s</div>' % (label_html, kr(v['price']), stock, btn)
    avail = 'https://schema.org/InStock' if p['in_stock'] else 'https://schema.org/OutOfStock'
    schema = {'@context': 'https://schema.org', '@type': 'Product', 'name': namn, 'image': [abs_img(p['img'])], 'description': n_ing, 'category': cat['name'],
              'brand': {'@type': 'Brand', 'name': p['brand']}, 'url': BASE + url,
              'offers': {'@type': 'Offer', 'price': '%.2f' % p['price'], 'priceCurrency': 'SEK', 'availability': avail, 'url': BASE + url}}
    crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Hem', 'item': BASE + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': cat['name'], 'item': BASE + cat['url']},
        {'@type': 'ListItem', 'position': 3, 'name': namn}]}
    head = ('<!doctype html>\n<html lang="sv">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n<link rel="canonical" href="%s">\n<meta name="robots" content="index, follow, max-image-preview:large">\n'
            '<meta property="og:locale" content="sv_SE"><meta property="og:site_name" content="Bastuboden"><meta property="og:type" content="website">\n'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">\n<meta property="og:image" content="%s">\n'
            '<meta name="twitter:card" content="summary_large_image">\n<meta name="theme-color" content="#2E4A3B"><link rel="icon" href="/favicon.svg" type="image/svg+xml">\n%s\n%s\n') % (
        E(ttl), E(n_ing), BASE + url, E(ttl), E(n_ing), BASE + url, E(abs_img(p['img'])), jsonld(schema), jsonld(crumbs))
    pris = ('från ' if len({v['price'] for v in p['variants']}) > 1 else '') + kr(p['price'])
    reg = ' <span class="muted" style="font-size:15px">Ord. pris %s</span>' % kr(p['regular']) if p['regular'] else ''
    notice = '' if p['in_stock'] else '<p class="tax-note"><strong>Slut i lager hos butiken just nu.</strong> Kolla hos butiken för information om när den kommer tillbaka.</p>'
    desc_block = ('<details open data-mobile-closed><summary>Beskrivning</summary><div class="acc-body"><p>%s</p><p class="tax-note">Text från butikens produktflöde.</p></div></details>' % E(p['desc'])) if p['desc'] else ''
    facts = [('Märke', p['brand'])]
    v0 = p['variants'][0]
    for k, key in (('Material', 'material'),):
        if v0.get(key):
            facts.append((k, v0[key]))
    cols = [v.get('color') for v in p['variants'] if v.get('color')]
    if cols:
        facts.append(('Färger', ', '.join(dict.fromkeys(cols))))
    facts_html = '<ul>' + ''.join('<li>%s: %s</li>' % (E(a), E(b)) for a, b in facts) + '</ul><p>Säljs av %s. Uppgifter om storlek, innehåll och villkor lämnas av butiken.</p>' % STORE
    others_html = ''
    if others:
        others_html = '<section class="section section-panel"><div class="section-head"><h2>Du kanske också gillar</h2></div><div class="grid grid-products">%s</div></section>' % ''.join(card(o) for o in others)
    body = '''<main id="main">
  <nav class="crumbs" aria-label="Brödsmulor">
    <ol><li><a href="/">Hem</a></li><li><a href="%(curl)s">%(cname)s</a></li><li aria-current="page">%(namn)s</li></ol>
  </nav>

  <div class="product">
    <div class="gallery">
      <img class="media r-1x1" style="max-width:480px;margin-inline:auto;object-fit:contain" src="%(src)s" alt="%(alt)s" width="480" height="480">
    </div>

    <div class="buy">
      <div class="buy-head">
        <a class="eyebrow" href="%(curl)s">%(cname)s</a>
        <h1>%(namn)s</h1>
        <p class="price">%(pris)s%(reg)s</p>
        <p class="tax-note">Pris hos butiken, kontrollerat %(datum)s. Det kan ändras. Frakt och villkor ser du hos butiken.</p>
      </div>
      %(notice)s
      %(rows)s
      <p class="tax-note">Länkarna går till %(store)s. De är <a href="/sa-finansieras-bastuboden/">affiliate-länkar</a>: vi kan få en provision om du köper, utan extra kostnad för dig.</p>

      <div class="accordion">
        %(desc)s
        <details><summary>Bra att veta</summary><div class="acc-body">%(advice)s</div></details>
        <details><summary>Fakta</summary><div class="acc-body">%(facts)s</div></details>
      </div>
    </div>
  </div>

  %(others)s
''' % dict(curl=cat['url'], cname=E(cat['name']), namn=E(namn), src=E(p['img']), alt=E(namn), pris=pris, reg=reg, datum=sv_date(CHECKED), notice=notice, rows=rows,
           store=STORE, desc=desc_block, advice=ADVICE[p['cat']], facts=facts_html, others=others_html)
    return head + top + body + foot


for p in prods:
    same = [o for o in prods if o['cat'] == p['cat'] and o['slug'] != p['slug'] and not o['acc']]
    pos = [o['slug'] for o in same]
    d = 'produkt/%s' % p['slug']
    os.makedirs(d, exist_ok=True)
    open(d + '/index.html', 'w', encoding='utf-8').write(page(p, same[:4]))

# kategorisidor
active_cats = []
for key, cat in CATEGORIES.items():
    f = cat['url'].strip('/') + '/index.html'
    if not os.path.exists(f):
        continue
    mine = [p for p in prods if p['cat'] == key or ALSO.get(p['slug']) == key]
    if not mine:
        continue
    src = open(f, encoding='utf-8').read()
    if key == 'eteriska-oljor':
        # lägger Bast Sauna-doften i oljesidans produktgrid, efter de ordinarie produkterna
        cards = ''.join(card(p) for p in mine)
        blk = '<!--BS-OLJOR-START-->' + cards + '<!--BS-OLJOR-SLUT-->'
        if '<!--BS-OLJOR-START-->' in src:
            src = re.sub(r'<!--BS-OLJOR-START-->.*?<!--BS-OLJOR-SLUT-->', lambda m: blk, src, flags=re.S)
        else:
            src = src.replace('<!--PRODUKTER-SLUT-->', '<!--PRODUKTER-SLUT-->\n        ' + blk, 1)
        open(f, 'w', encoding='utf-8').write(src)
        continue
    if '<!--BS-START-->' not in src:
        print('OBS: markör saknas i', f)
        continue
    main_p = [p for p in mine if not p['acc']]
    acc_p = [p for p in mine if p['acc']]
    blk = ''
    if main_p:
        blk += '<div class="grid grid-products">%s</div>' % ''.join(card(p) for p in main_p)
    if acc_p:
        blk += '<h2 style="margin-top:40px">Tillbehör</h2><div class="grid grid-products">%s</div>' % ''.join(card(p) for p in acc_p)
    blk += ('<p class="tax-note" style="margin-top:20px">Priser hos %s, kontrollerade %s. Länkarna är <a href="/sa-finansieras-bastuboden/">affiliate-länkar</a>: '
            'vi kan få en provision om du köper, utan extra kostnad för dig.</p>') % (STORE, sv_date(CHECKED))
    new = '<!--BS-START-->' + blk + '<!--BS-SLUT-->'
    src = re.sub(r'<!--BS-START-->.*?<!--BS-SLUT-->', lambda m: new, src, flags=re.S)
    src = src.replace('<meta name="robots" content="noindex, follow">', '<meta name="robots" content="index, follow, max-image-preview:large">')
    open(f, 'w', encoding='utf-8').write(src)
    active_cats.append(cat['url'])

urls = active_cats + ['/produkt/%s/' % p['slug'] for p in prods]
# städa sidor som vi byggt tidigare men som inte längre ska finnas
import shutil
try:
    prev = json.load(open('data/aktiva-produktsidor-bs.json'))
except Exception:
    prev = []
gone = [u for u in prev if u.startswith('/produkt/') and u not in urls]
for u in gone:
    shutil.rmtree(u.strip('/'), ignore_errors=True)
    print('Tog bort:', u)
json.dump(urls, open('data/aktiva-produktsidor-bs.json', 'w'), indent=0)

# --- startsidans kategorikort: produktbild i stället för illustration
PREFER = {
    'bastutalt': ['naver-talt', 'bjork-talt', 'lov-talt', 'naver-basic'],
    'bastumossor': ['bastumossa-100-ull'],
    'bastukladder': ['morgonrock-bast'],
    'bastuhanddukar': ['bastuhandduk-bast-sauna', 'badlakan-bast-sauna'],
    'bastutermometrar': ['bastutermometer-bast'],
    'sauna-ice': ['sauna-ice'],
    'bastustavor-skopor': ['hink-och-skopa'],
}
try:
    home = open('index.html', encoding='utf-8').read()
    changed = False
    def set_card_img(home, url, src, alt):
        pat = re.compile(r'(<a class="card cat-card" href="%s"><img class="media r-1x1" src=")[^"]*(" alt=")[^"]*(")' % re.escape(url))
        new = pat.sub(lambda m: m.group(1) + E(src) + m.group(2) + E(alt) + m.group(3), home, count=1)
        return new
    for key, prefs in PREFER.items():
        mine = [p for p in prods if (p['cat'] == key or ALSO.get(p['slug']) == key) and p.get('img')]
        pick = next((p for sl in prefs for p in mine if p['slug'] == sl), None) or (mine[0] if mine else None)
        if not pick:
            continue
        new = set_card_img(home, CATEGORIES[key]['url'], pick['img'], pick['name'])
        if new != home:
            home, changed = new, True
    # eteriska oljor: Healthwell-bild från paketet
    if os.path.exists('eteriska-oljor/index.html'):
        pp = open('eteriska-oljor/index.html', encoding='utf-8').read()
        m = re.search(r'<a class="card" href="/produkt/pure-bastupaket/"><img class="media[^"]*" src="([^"]+)"', pp)
        if m:
            new = set_card_img(home, '/eteriska-oljor/', m.group(1), 'Eteriska oljor för bastun')
            if new != home:
                home, changed = new, True
    if changed:
        open('index.html', 'w', encoding='utf-8').write(home)
except Exception as ex:
    print('OBS: kunde inte uppdatera startsidans kategoribilder:', ex)

with open('data/lankrapport-bs.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['sida', 'produkt', 'variant', 'pris', 'lager', 'epi', 'lank', 'kontrollerad'])
    for p in prods:
        code = 'bb-produkt-' + p['slug']
        for v in p['variants']:
            w.writerow([BASE + '/produkt/%s/' % p['slug'], p['name'], v['label'], v['price'], v['availability'], code, with_epi(v['link'], code), CHECKED])

# sitemap: lägg till saknade adresser (gen-bygget skriver om hela filen med samma lista)
sm = open('sitemap.xml', encoding='utf-8').read()
for u in gone:
    sm = re.sub(r'\s*<url><loc>%s%s</loc>.*?</url>' % (re.escape(BASE), re.escape(u)), '', sm)
for u in urls:
    if BASE + u not in sm:
        sm = sm.replace('</urlset>', '  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n</urlset>' % (BASE, u, CHECKED))
open('sitemap.xml', 'w', encoding='utf-8').write(sm)
print('Klart: %d produktsidor, %d kategorier fyllda.' % (len(prods), len(active_cats)))
