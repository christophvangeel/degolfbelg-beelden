# degolfbelg-beelden

Openbare beelden en post-workflow voor Instagram **@degolfbelg**. Instagram haalt de afbeeldingen
op via een openbare link, daarom staat deze repo op openbaar. De sleutel staat als secret
`INSTAGRAM_TOKEN` en is nooit zichtbaar.

## Een post klaarzetten

Maak een map `posts/<datum>_<naam>/` met:

- `1_*.png`, `2_*.png`, ... de slides in volgorde (1 = gewone post, 2 tot 10 = carrousel), 1080x1350 (4:5)
- `bijschrift.txt` het bijschrift

## Posten (ook vanaf je gsm)

GitHub-app → deze repo → **Actions** → **Instagram posten** → **Run workflow**:

- `map`: bv. `posts/2026-12-10_pieters`
- `publiceer` uit: proefdraai, controleert sleutel, beelden en bijschrift, post niets
- `publiceer` aan: zet de JPEG's online, post op Instagram en bewaart de link in `gepost.txt`
  (zo kan dezelfde post nooit twee keer online gaan)

## Sleutel

De sleutel komt uit de Meta-app `degolfbelg-poster` (Unified login, system-user token) en verloopt niet.
**Instagram-sleutel controleren** kijkt elke maandag (en bij elke push) of hij nog werkt. Wordt die rood,
maak dan in het Meta App Dashboard een nieuwe sleutel en zet hem opnieuw als `INSTAGRAM_TOKEN`.
