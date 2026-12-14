#!/usr/bin/env python3
"""Hämtar produktfeeden och sparar uppgifter för de produkter som står i data/produkter.csv.

Feed-adressen innehåller dina partner-id och ska INTE ligga i repot.
Den läses från miljövariabeln FEED_URL (på GitHub: Settings > Secrets > FEED_URL).

Körs så här lokalt:   FEED_URL='https://...' python3 tools/sync_products.py
Skriver:              data/products.json  och  images/produkter/hp/<id>.jpg
Om något går fel avbryts körningen utan att ändra några filer.
"""
import csv, json, os, sys, datetime, urllib.request, xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
G = '{http://base.google.com/ns/1.0}'


def fail(msg):
    print('FEL:', msg, file=sys.stderr)
    sys.exit(1)


def get(url, limit):
    req = urllib.request.Request(url, headers={'User-Agent': 'Bastuboden-sync/1.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        ctype = r.headers.get('Content-Type', '')
        data = r.read(limit + 1)
    if len(data) > limit:
        fail('Filen är större än tillåtet: ' + url.split('?')[0])
    return data, ctype


feed_url = os.environ.get('FEED_URL', '').strip()
if not feed_url:
    fail('FEED_URL saknas. Lägg feed-adressen som hemlighet på GitHub (se README).')

wanted = []
with open('data/produkter.csv', encoding='utf-8-sig', newline='') as f:
    for row in csv.DictReader(f, delimiter=';'):
        if row['aktiv'].strip().lower() == 'ja':
            wanted += [i.strip() for i in row['ids'].split('|') if i.strip()]
if not wanted:
    fail('Inga aktiva produkter i data/produkter.csv')

raw, _ = get(feed_url, 30 * 1024 * 1024)
try:
    root = ET.fromstring(raw)
except ET.ParseError as e:
    fail('Feeden gick inte att läsa som XML: %s' % e)

feed = {}
for it in root.iter('item'):
    i = (it.findtext(G + 'id') or '').strip()
    if i:
        feed[i] = it
if len(feed) < 5:
    fail('Feeden innehöll misstänkt få produkter (%d). Avbryter.' % len(feed))

try:
    old = json.load(open('data/products.json', encoding='utf-8'))
except FileNotFoundError:
    old = {'items': {}}
items = old.get('items', {})
found = 0
for i in wanted:
    it = feed.get(i)
    if it is None:
        if i in items:
            items[i]['missing'] = True
        print('Hittades inte i feeden:', i)
        continue
    found += 1
    price = (it.findtext(G + 'price') or '').split()
    sale = (it.findtext(G + 'sale_price') or '').split()
    use = sale if sale and sale[0] else price
    try:
        amount = float(use[0].replace(',', '.'))
    except Exception:
        print('Ogiltigt pris för', i, use)
        continue
    prev = items.get(i, {})
    items[i] = {
        'title': (it.findtext('title') or '').strip(),
        'price': amount,
        'currency': use[1] if len(use) > 1 else 'SEK',
        'availability': (it.findtext(G + 'availability') or '').strip(),
        'size': (it.findtext(G + 'size') or '').strip(),
        'brand': (it.findtext(G + 'brand') or '').strip(),
        'link': (it.findtext('link') or '').strip(),
        'image_url': (it.findtext(G + 'image_link') or '').strip(),
        'image': prev.get('image', ''),
        'missing': False,
        'verified': True,
    }
    # ladda ner bilden till repot (snabbare sajt, inga tredjepartsanrop för besökaren)
    url = items[i]['image_url']
    local = 'images/produkter/hp/%s.jpg' % i
    if url and (not os.path.exists(local) or prev.get('image_url') != url):
        try:
            data, ctype = get(url, 2 * 1024 * 1024)
            if ctype.startswith('image/') and len(data) > 1000:
                open(local, 'wb').write(data)
        except Exception as e:
            print('Kunde inte hämta bild för', i, e)
    if os.path.exists(local):
        items[i]['image'] = '/' + local

if found == 0:
    fail('Ingen av de valda produkterna fanns i feeden. Avbryter utan ändringar.')

out = {'updated': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d'), 'source': 'feed', 'items': items}
json.dump(out, open('data/products.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
print('Klart: %d av %d produkter uppdaterade.' % (found, len(wanted)))
