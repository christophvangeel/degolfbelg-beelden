#!/usr/bin/env python3
"""Tekent het verhaal (story, 1080x1920) bij een post: slide 1 op een effen achtergrond, zonder extra tekst.

Voorbeeld bekijken (zet niets online):
    python3 verhaal.py posts/2026-12-30_geerebaert_wint /tmp/verhaal.jpg

instagram_post.py roept maak() zelf aan. Kleuren staan in verhaal.json.
Dit bestand is gelijk in elke beeldenrepo; alleen verhaal.json verschilt.
Staat er een eigen verhaal.png (1080x1920) in de postmap, dan wordt dat beeld gebruikt.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HIER = Path(__file__).resolve().parent
BREED, HOOG = 1080, 1920
KADER = (960, 1200)  # grootste maat van de slide; blijft weg van de knoppen van Instagram boven en onder


def _rgb(hex_):
    return tuple(int(hex_.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))


def _lijkt(a, b, marge=12):
    return all(abs(x - y) <= marge for x, y in zip(a, b))


def zonder_swipe(slide, accent):
    """Haalt het vak "Swipe voor ..." rechtsonder weg: in een verhaal springt swipen naar een ander account."""
    if slide.size != (1080, 1350):
        return slide
    achter, x, ys = slide.getpixel((5, 5)), 1004, []
    if _lijkt(achter, accent):
        return slide
    for y in range(1349, 1150, -1):
        if _lijkt(slide.getpixel((x, y)), accent):
            ys.append(y)
        elif ys:
            break
    if not 40 <= len(ys) <= 90:
        return slide
    onder, boven = ys[0], ys[-1]
    links = x
    while links > 0 and _lijkt(slide.getpixel((links - 1, boven + 3)), accent):
        links -= 1
    if not 250 <= x - links <= 700:  # een gemarkeerde rij in de tabel is breder
        return slide
    uit = slide.copy()
    ImageDraw.Draw(uit).rectangle((links - 2, boven - 2, 1010, onder + 2), fill=achter)
    return uit


def maak(slide_pad, doel):
    """Tekent het verhaal voor slide 1 en bewaart het als JPEG in doel."""
    Path(doel).parent.mkdir(parents=True, exist_ok=True)
    eigen = Path(slide_pad).parent / "verhaal.png"
    if eigen.exists():
        with Image.open(eigen) as im:
            if im.size != (BREED, HOOG):
                raise SystemExit(f"FOUT: verhaal.png is {im.width}x{im.height}, moet {BREED}x{HOOG} zijn")
            im.convert("RGB").save(doel, "JPEG", quality=92, optimize=True)
        return Path(doel)
    kleuren = json.loads((HIER / "verhaal.json").read_text(encoding="utf-8"))
    accent, donker = _rgb(kleuren["scorekaart"]), _rgb(kleuren["vooruitblik"])
    with Image.open(slide_pad) as im:
        slide = zonder_swipe(im.convert("RGB"), accent)
    # Achtergrond in de accentkleur; is de slide zelf in die kleur, dan omgekeerd.
    achter = donker if _lijkt(slide.getpixel((5, 5)), accent) else accent
    schaal = min(KADER[0] / slide.width, KADER[1] / slide.height)
    slide = slide.resize((round(slide.width * schaal), round(slide.height * schaal)), Image.LANCZOS)

    beeld = Image.new("RGB", (BREED, HOOG), achter)
    beeld.paste(slide, ((BREED - slide.width) // 2, (HOOG - slide.height) // 2))
    beeld.save(doel, "JPEG", quality=92, optimize=True)
    return Path(doel)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Gebruik: python3 verhaal.py <postmap> <uitvoer.jpg>")
    from instagram_post import slides_zoeken

    print(maak(slides_zoeken(Path(sys.argv[1]))[0], sys.argv[2]))
