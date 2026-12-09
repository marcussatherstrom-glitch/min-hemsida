# Bastuboden

Statisk webbplats för Bastuboden (bastutillbehör). Ren HTML, CSS och JavaScript – inget byggsteg behövs.

## Sidor

| Fil | Innehåll |
| --- | --- |
| `index.html` | Startsida |
| `eteriska-oljor.html` | Kategorisida (mall för alla kategorier) |
| `produkt.html` | Produktsida (mall för alla produkter) |
| `artikel.html` | Bloggartikel med innehållsförteckning |
| `om-oss.html` | Om oss och kontakt |
| `css/style.css` | All design. Färger och typsnitt ligger som variabler överst. |
| `js/main.js` | Meny, storleksval, antal, filter på mobil |

## Så provar du sidan lokalt

Öppna `index.html` i webbläsaren, eller kör `python3 -m http.server` i mappen och gå till http://localhost:8000.

## Att fylla i

- Texter i `[hakparenteser]` är platshållare.
- Bildplatser är `<div class="media ph …">`. Byt mot `<img class="media r-1x1" src="bilder/fil.jpg" alt="Beskrivning">` (använd rätt proportionsklass: `r-1x1`, `r-4x3`, `r-5x4`, `r-16x10`, `r-16x7`).

## Inte klart ännu

- **Varukorg och kassa:** kräver en shopplösning (t.ex. Shopify, Snipcart eller liknande). Knappen "Lägg i varukorg" är avstängd tills dess.
- **Formulär:** kontaktformuläret och nyhetsbrevet skickar inget ännu. Koppla ett formulärsystem och ta bort `data-placeholder-form` på `<form>`.
- **Typsnitt:** laddas från Google Fonts. Av integritetsskäl (GDPR) kan de med fördel hostas lokalt.
