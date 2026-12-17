#!/usr/bin/env python3
"""Bygger kategorisidan /bastudofter/ från de produktkort som redan finns på
/eteriska-oljor/ och /sauna-ice/. Allt som har med doft för bastun hamnar här.
Körs EFTER build_products.py och build_bastsauna.py (ingen nätverksanvändning)."""
import os, re, html, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
BASE = 'https://bastuboden.se'
SLUG = 'bastudofter'
TITLE = 'Bastudofter – eteriska oljor, Sauna Ice och dofter för bastun | Bastuboden'
DESC = 'Bastudofter: eteriska oljor, Sauna Ice mentolkristaller och doft för löylyn. Så väljer du doft till bastun och använder den säkert.'
H1 = 'Bastudofter'
INTRO = 'Allt som ger bastun doft: eteriska oljor, doftblandningar och Sauna Ice med mentol. Här samlar vi dofterna för löylyn på ett ställe, med tips om hur du väljer och använder dem säkert.'

CARD = re.compile(r'<a class="card" href="/produkt/[^"]+/">.*?</a>', re.S)

def cards_from(path, start=None):
    if not os.path.exists(path):
        return []
    s = open(path, encoding='utf-8').read()
    if start:
        a, b = start
        m = re.search(a + '(.*?)' + b, s, re.S)
        s = m.group(1) if m else ''
    return CARD.findall(s)

oil = cards_from('eteriska-oljor/index.html')
ice = cards_from('sauna-ice/index.html', ('<!--BS-START-->', '<!--BS-SLUT-->'))
seen, cards = set(), []
for c in oil + ice:
    h = re.search(r'href="([^"]+)"', c).group(1)
    if h not in seen:
        seen.add(h); cards.append(c)
if not cards:
    print('Inga produkter att visa på /bastudofter/ – hoppar över'); raise SystemExit

tpl = open('eteriska-oljor/index.html', encoding='utf-8').read()
head, rest = tpl.split('<main id="main">', 1)
tail = rest.split('</main>', 1)[1]
E = html.escape
URL = '/%s/' % SLUG
head = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % E(TITLE), head, flags=re.S)
head = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + E(DESC, True) + m.group(2), head)
head = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + E(TITLE, True) + m.group(2), head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + E(DESC, True) + m.group(2), head)
head = head.replace(BASE + '/eteriska-oljor/', BASE + URL)
head = head.replace('"name":"Eteriska oljor"', '"name":"%s"' % H1)

BODY = '''<h2>Bastudofter: så väljer du doft till bastun</h2>
      <p>Doften är en stor del av bastuupplevelsen. När du kastar doftande vatten på stenarna sprids den tillsammans med ångan, och stämningen i bastun förändras direkt. Här har vi samlat det som ger bastun doft: <a href="/eteriska-oljor/">eteriska oljor</a>, färdiga doftblandningar och <a href="/sauna-ice/">Sauna Ice</a> med mentol.</p>
      <h3>Doftfamiljer att välja bland</h3>
      <p><strong>Barr och skog</strong>, som tallbarr och enbär, doftar som en promenad i skogen. <strong>Frisk och mintig</strong> doft, som eukalyptus, grönmynta och mentol, känns klar och sval. <strong>Citrus</strong>, som apelsin, är fräsch och mjuk. <strong>Blommig</strong> doft, som lavendel, är lugn och passar kvällsbadet. Det finns också säsongsdofter, som jultema. Vill du prova flera finns <a href="/produkt/pure-bastupaket/">Bastupaketet</a> med tre oljor.</p>
      <h3>Oljor, blandningar eller mentolkristaller?</h3>
      <p>Eteriska oljor blandas med vatten och kastas på stenarna lite i taget. Färdiga doftblandningar sparar dig valet när du vill ha en viss stämning. Sauna Ice är mentolkristaller som löses upp i varmt vatten och ger en kylig, mintig doft. Läs <a href="/bastubloggen/dofter-i-bastun/">dofter i bastun</a>, <a href="/bastubloggen/basta-bastuoljan/">bästa bastuoljan</a> och <a href="/bastubloggen/vad-ar-sauna-ice/">vad är Sauna Ice</a>.</p>
      <h3>Så använder du doft i bastun</h3>
      <p>Blanda doften med vatten och häll aldrig outspädd olja direkt på stenarna, om inte produkten uttryckligen säger att du får det. Börja med lite, kasta lite i taget och följ alltid anvisningen på förpackningen. Läs mer om <a href="/bastubloggen/eteriska-oljor-i-bastun/">eteriska oljor i bastun</a>, <a href="/bastubloggen/sa-anvander-du-mentolkristaller-i-bastun/">mentolkristaller i bastun</a>, <a href="/bastubloggen/vad-ar-loyly/">löyly</a> och <a href="/bastubloggen/vad-ar-aufguss/">aufguss</a>.</p>
      <h3>Tänk på säkerheten</h3>
      <p>Dofter kan irritera känsliga personer, särskilt den som har astma eller allergi. Fråga de andra i bastun innan du kastar doftande vatten. Förvara oljor och kristaller oåtkomligt för barn och husdjur, och fråga barnmorska eller läkare om du är gravid. Lägg inte mentolkristaller direkt på elaggregatets värmeelement.</p>
      <h3>Vanliga frågor om bastudofter</h3>
      <p><strong>Vilken doft ska jag välja?</strong> Det är en smaksak. Frisk eukalyptus och mynta är populärt, apelsin är mjukt och lavendel är lugnt. <strong>Kan man blanda dofter?</strong> Ja, men börja med en doft i taget så att du vet vad du gillar. <strong>Hur länge håller doften?</strong> Den sprids i några minuter, så kasta lite i taget. <strong>Passar dofterna i infraröd bastu?</strong> Det beror på bastun: en infraröd bastu har inga stenar att kasta vatten på, så följ tillverkarens anvisningar.</p>
      <p>Kompletterar du med en <a href="/bastumossor/">bastumössa</a> och <a href="/bastustavor-skopor/">bastustävor och skopor</a> blir badet ännu bättre.</p>'''

n = len(cards)
main = f'''<main id="main">
  <nav class="crumbs" aria-label="Brödsmulor">
    <ol><li><a href="/">Hem</a></li><li><a href="/eteriska-oljor/">Handla</a></li><li aria-current="page">{H1}</li></ol>
  </nav>
  <div class="page-head">
    <h1>{H1}</h1>
    <p>{INTRO}</p>
  </div>

  <div class="listing">

    <div class="listing-main">
      <div class="listing-bar">
        <p class="muted">{n} produkter</p>
      </div>
      <div class="grid grid-products">
        {chr(10).join('        ' + c for c in cards).strip()}
      </div>
    </div>
  </div>

  <section class="section section-panel">
    <div class="seo-text">
      {BODY}
    </div>
  </section>
</main>'''
os.makedirs(SLUG, exist_ok=True)
open(SLUG + '/index.html', 'w', encoding='utf-8').write(head + main + tail)

# länk i sidfot (alla sidor) och i sitemap
foot_a = '<a href="/eteriska-oljor/">Eteriska oljor</a>'
foot_b = foot_a + '<a href="/bastudofter/">Bastudofter</a>'
import glob
for f in glob.glob('**/*.html', recursive=True):
    s = open(f, encoding='utf-8').read()
    if foot_a in s and '/bastudofter/' not in s.split('<footer', 1)[-1]:
        s = s.replace(foot_a, foot_b, 1) if '<footer' not in s else (s.split('<footer', 1)[0] + '<footer' + s.split('<footer', 1)[1].replace(foot_a, foot_b, 1))
        open(f, 'w', encoding='utf-8').write(s)
sm = open('sitemap.xml', encoding='utf-8').read()
if BASE + URL not in sm:
    sm = sm.replace('</urlset>', '  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n</urlset>' % (BASE, URL, datetime.date.today().isoformat()))
    open('sitemap.xml', 'w', encoding='utf-8').write(sm)
print('Klart: /bastudofter/ med %d produkter.' % n)
