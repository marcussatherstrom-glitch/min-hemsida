#!/usr/bin/env python3
"""Hämtar Bast Saunas produktfeed (Adtraction) och sparar data + bilder.

Feed-adressen innehåller dina partner-id och ska INTE ligga i repot.
Den läses från miljövariabeln FEED_URL_BASTSAUNA (GitHub: Settings > Secrets > Actions).

Skriver:  data/bastsauna-feed.json   (alla produkter i feeden, kompakt)
          data/bastsauna-oversikt.csv (läsbar lista, för att välja produkter)
          images/produkter/bs/<id>.<ext>  (bilder för de valda produkterna)
Om något går fel avbryts körningen utan att ändra några filer.
"""
import csv, json, os, sys, io, datetime, urllib.request, xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from bs_common import handle_of, group_products

G = '{http://base.google.com/ns/1.0}'


def get(url, limit):
    req = urllib.request.Request(url, headers={'User-Agent': 'Bastuboden-sync/1.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        ctype = r.headers.get('Content-Type', '')
        data = r.read(limit + 1)
    if len(data) > limit:
        raise RuntimeError('Filen är för stor: ' + url.split('?')[0])
    return data, ctype


def num(s):
    try:
        return float((s or '').split()[0].replace(',', '.'))
    except Exception:
        return None


url = os.environ.get('FEED_URL_BASTSAUNA', '').strip()
if not url:
    print('FEED_URL_BASTSAUNA saknas, hoppar över Bast Sauna.')
    sys.exit(0)

raw, _ = get(url, 40 * 1024 * 1024)
try:
    root = ET.fromstring(raw)
except ET.ParseError as e:
    print('FEL: feeden gick inte att läsa som XML:', e, file=sys.stderr)
    sys.exit(1)

items = {}
for it in root.iter('item'):
    i = (it.findtext(G + 'id') or '').strip()
    if not i:
        continue
    price, sale = num(it.findtext(G + 'price')), num(it.findtext(G + 'sale_price'))
    link = (it.findtext('link') or '').strip()
    items[i] = {
        'title': (it.findtext('title') or '').strip(),
        'description': ' '.join((it.findtext('description') or '').split())[:1500],
        'price': sale if sale else price,
        'regular_price': price if sale and price and sale < price else None,
        'currency': 'SEK',
        'availability': (it.findtext(G + 'availability') or '').strip(),
        'brand': (it.findtext(G + 'brand') or '').strip(),
        'color': (it.findtext(G + 'color') or '').strip(),
        'size': (it.findtext(G + 'size') or '').strip(),
        'material': (it.findtext(G + 'material') or '').strip(),
        'group': (it.findtext(G + 'item_group_id') or '').strip(),
        'handle': handle_of(link),
        'link': link,
        'image_url': (it.findtext(G + 'image_link') or '').strip(),
    }
if len(items) < 20:
    print('FEL: feeden innehöll misstänkt få produkter (%d). Avbryter.' % len(items), file=sys.stderr)
    sys.exit(1)

# bilder för valda produkter
os.makedirs('images/produkter/bs', exist_ok=True)
try:
    old = json.load(open('data/bastsauna-feed.json', encoding='utf-8'))['items']
except Exception:
    old = {}
chosen = group_products(items)
try:
    from PIL import Image
except Exception:
    Image = None
n_img = 0
for p in chosen:
    for v in p['variants']:
        u = v.get('image_url')
        if not u:
            continue
        base = 'images/produkter/bs/' + v['id']
        have = [f for f in os.listdir('images/produkter/bs') if f.startswith(v['id'] + '.')]
        if have and old.get(v['id'], {}).get('image_url') == u:
            items[v['id']]['image'] = '/images/produkter/bs/' + have[0]
            continue
        try:
            data, ctype = get(u, 8 * 1024 * 1024)
            if not ctype.startswith('image/') or len(data) < 1000:
                continue
            if Image:
                im = Image.open(io.BytesIO(data))
                im.thumbnail((900, 900))
                if im.mode in ('RGBA', 'LA', 'P'):
                    bg = Image.new('RGB', im.size, (255, 255, 255))
                    im = im.convert('RGBA')
                    bg.paste(im, mask=im.split()[-1])
                    im = bg
                im.convert('RGB').save(base + '.jpg', 'JPEG', quality=84, optimize=True)
                ext = 'jpg'
            else:
                ext = 'png' if 'png' in ctype else 'webp' if 'webp' in ctype else 'jpg'
                open(base + '.' + ext, 'wb').write(data)
            items[v['id']]['image'] = '/images/produkter/bs/%s.%s' % (v['id'], ext)
            n_img += 1
        except Exception as e:
            print('Kunde inte hämta bild för', v['id'], e)
for i, it in items.items():
    if 'image' not in it and old.get(i, {}).get('image'):
        it['image'] = old[i]['image']

out = {'updated': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d'), 'source': 'feed', 'items': items}
json.dump(out, open('data/bastsauna-feed.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
with open('data/bastsauna-oversikt.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['id', 'titel', 'handle', 'pris', 'lager', 'vald_kategori'])
    sel = {v['id']: p['cat'] + (' (tillbehör)' if p['acc'] else '') for p in chosen for v in p['variants']}
    for i, it in sorted(items.items(), key=lambda kv: kv[1]['title']):
        w.writerow([i, it['title'], it['handle'], it['price'], it['availability'], sel.get(i, '')])
print('Klart: %d produkter i feeden, %d valda, %d nya bilder.' % (len(items), len(sel), n_img))
