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

Zolang de repo-variabele `IG_USER_ID_FR` niet bestaat, post `beide` alleen in het Nederlands.

## Frans account @degolfbelg_fr koppelen

1. Instagram-account `degolfbelg_fr` aanmaken en omzetten naar een professioneel account (bedrijf).
2. Een Facebook-pagina (bv. "Degolfbelg FR") maken en het account eraan koppelen.
3. In het bedrijfsportfolio "Degolfbelg": de pagina en het Instagram-account toevoegen en ze allebei
   toewijzen aan de system user van `degolfbelg-poster` (volledige controle). De sleutel blijft dezelfde.
4. Actions → **Instagram-sleutel controleren** → Run: de stap "@degolfbelg_fr" toont het id van het account.
5. Settings → Secrets and variables → Actions → **Variables** → `IG_USER_ID_FR` = dat id.

## Sleutel

De sleutel komt uit de Meta-app `degolfbelg-poster` (Unified login, system-user token) en verloopt niet.
**Instagram-sleutel controleren** kijkt elke maandag (en bij elke push) of hij nog werkt. Wordt die rood,
maak dan in het Meta App Dashboard een nieuwe sleutel en zet hem opnieuw als `INSTAGRAM_TOKEN`.
