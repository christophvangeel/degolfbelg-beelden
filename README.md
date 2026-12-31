# degolfbelg-beelden

Openbare beelden en post-workflow voor Instagram **@degolfbelg** (Nederlands) en **@degolfbelg_fr** (Frans). Instagram haalt de afbeeldingen
op via een openbare link, daarom staat deze repo op openbaar. De sleutel staat als secret
`INSTAGRAM_TOKEN` en is nooit zichtbaar.

## Een post klaarzetten

Maak een map `posts/<datum>_<naam>/` met:

- `1_*.png`, `2_*.png`, ... de slides in volgorde (1 = gewone post, 2 tot 10 = carrousel), 1080x1350 (4:5)
- `bijschrift.txt` het bijschrift
- `tags.json` (optioneel) wie getagd wordt per slide
- `fr/` dezelfde post in het Frans: evenveel slides, eigen `bijschrift.txt` en `tags.json`

## Posten (ook vanaf je gsm)

GitHub-app → deze repo → **Actions** → **Instagram posten** → **Run workflow**:

- `map`: bv. `posts/2026-12-10_pieters`
- `taal`: `beide` (standaard: NL naar @degolfbelg en `fr/` naar @degolfbelg_fr), `nl` of `fr`
- `publiceer` uit: proefdraai, controleert sleutel, beelden en bijschrift, post niets
- `publiceer` aan: zet de JPEG's online, post op Instagram en bewaart de link in `gepost.txt`
  (zo kan dezelfde post nooit twee keer online gaan; de Franse link komt in `fr/gepost.txt`)

Zolang `IG_USER_ID_FR` (variabele) en `INSTAGRAM_TOKEN_FR` (secret) allebei ontbreken, post `beide` alleen in het Nederlands.

## Verhaal (story)

Alleen als Christoph erom vraagt, komt er bij een post ook een verhaal van 1080x1920: slide 1 op een effen achtergrond, zonder extra tekst, met alle
spelers uit `tags.json` vermeld (max. 20). Een verhaal kan via de API geen link, poll of locatie krijgen.

- Input `verhaal`: `nee` (standaard), `ja` (meteen na de post), of `alleen` (enkel het verhaal, bij een post die al online staat).
- Met `ja` of `alleen` tekent de proefdraai `jpg/verhaal.jpg` mee. Zelf bekijken: `python3 verhaal.py <postmap> /tmp/verhaal.jpg`.
- Weigert Instagram de tags, dan komt het verhaal er zonder. Lukt het verhaal niet, dan blijft de post staan en geeft de
  run een waarschuwing. Geplaatst = link in `verhaal.txt`, zo komt hetzelfde verhaal nooit twee keer online.
- Eigen beeld: zet `verhaal.png` (1080x1920) in de postmap. Kleuren staan in `verhaal.json`.

## Frans account @degolfbelg_fr koppelen

Zoals bij @degolfbelg (Unified login, zonder Facebook-pagina):

1. Instagram-account `degolfbelg_fr` aanmaken, professioneel maken (creator of bedrijf).
2. Meta App Dashboard → `degolfbelg-poster` → App-rollen: `degolfbelg_fr` als **Instagram Tester** toevoegen en de
   uitnodiging aanvaarden in Instagram (Instellingen → Apps en websites → Uitnodigingen voor testers).
3. In de app bij de Instagram-API-instellingen **Generate token** voor `degolfbelg_fr` en die sleutel als secret
   `INSTAGRAM_TOKEN_FR` in deze repo zetten.
4. **Instagram-sleutel controleren** draaien: de stap "@degolfbelg_fr" toont het account en zijn id.

Met een Facebook-sleutel (EAA...) is ook de repo-variabele `IG_USER_ID_FR` nodig; met een Instagram-sleutel (IG...) niet.
