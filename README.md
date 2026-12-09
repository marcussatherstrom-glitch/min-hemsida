# Bastuboden

Statisk webbplats för Bastuboden (bastutillbehör). Ren HTML, CSS och JavaScript – inget byggsteg behövs.

## Sidor

| Fil | Innehåll |
| --- | --- |
| `index.html` | Startsida |
| `eteriska-oljor/index.html` | Kategorisida (mall för alla kategorier) |
| `bastumossor/index.html` | Kategorisida för bastumössor |
| `produkt/<produktnamn>/index.html` | Produktsidor (kopiera en mapp för att lägga till en ny) |
| `images/produkter/` | Produktbilder |
| `bastubloggen/index.html` | Bloggens startsida (/bastubloggen/) |
| `bastubloggen/<artikelnamn>/index.html` | Bloggartikel med innehållsförteckning (/bastubloggen/artikelnamn/) |
| `om-oss/index.html` | Om oss och kontakt |
| `css/style.css` | All design. Färger och typsnitt ligger som variabler överst. |
| `js/main.js` | Meny och filter på mobil |

## Så provar du sidan lokalt

Kör `python3 -m http.server` i mappen och gå till http://localhost:8000.

## Att fylla i

- Texter i `[hakparenteser]` är platshållare.
- Bildplatser är `<div class="media ph …">`. Byt mot `<img class="media r-1x1" src="bilder/fil.jpg" alt="Beskrivning">` (använd rätt proportionsklass: `r-1x1`, `r-4x3`, `r-5x4`, `r-16x10`, `r-16x7`).

## Inte klart ännu

- **Affiliate-länkar:** ingen varukorg eller kassa. Knappen "Köp hos [Butik]" i `produkt/index.html` ska peka på din affiliate-länk (byt `[AFFILIATE-LÄNK]`). Länkarna har `rel="sponsored noopener"` och en affiliate-upplysning finns på sidan och i sidfoten.
- **Formulär:** kontaktformuläret och nyhetsbrevet skickar inget ännu. Koppla ett formulärsystem och ta bort `data-placeholder-form` på `<form>`.
- **Typsnitt:** laddas från Google Fonts. Av integritetsskäl (GDPR) kan de med fördel hostas lokalt.

## SEO och strukturerad data

Alla sidor har title, description, canonical, Open Graph och JSON-LD (Organization, WebSite, BreadcrumbList, BlogPosting, FAQPage, Product, CollectionPage). `sitemap.xml` och `robots.txt` ligger i roten. Produktsidorna saknar `offers` (pris) tills priserna är ifyllda.
