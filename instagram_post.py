#!/usr/bin/env python3
"""Post een afbeelding of carrousel naar Instagram (degolfbelg) via de officiële Instagram API.

Gebruik:
    python3 instagram_post.py posts/2026-12-10_pieters            # proefdraai: controleert alles, post niets
    python3 instagram_post.py posts/2026-12-10_pieters --publiceer

Een postmap bevat:
    1_*.png, 2_*.png, ...   de slides, in volgorde (1 bestand = gewone post, 2 tot 10 = carrousel)
    bijschrift.txt          het bijschrift
    bijschrift_slide_N.txt  optioneel: eigen bijschrift voor slide N (Instagram-functie
                            "meerdere bijschriften"; de API aanvaardt het maar toont het nog niet,
                            valt terug op een gewone carrousel als de API het weigert)
    tags.json               (optioneel) personen taggen per slide, bv.
                            {"1": [{"username": "sophiebert", "x": 0.5, "y": 0.2}], "2": ["sophiebert"]}
                            x/y (0-1) = plek op de slide; alleen een naam = midden bovenaan.
    fr/                     (optioneel) dezelfde post in het Frans voor @degolfbelg_fr: eigen slides,
                            bijschrift.txt en tags.json. Is zelf een postmap; moet evenveel slides hebben.

Verhaal (story) bij een post: slide 1 in staand formaat, met alle spelers uit tags.json vermeld:
    python3 instagram_post.py posts/2026-12-10_pieters --verhaal              # tekent jpg/verhaal.jpg, plaatst niets
    python3 instagram_post.py posts/2026-12-10_pieters --verhaal --publiceer  # plaatst alleen het verhaal
Een eigen beeld: zet verhaal.png (1080x1920) in de postmap. De API kan geen link, poll of locatie toevoegen.

Accounts zoeken waar de sleutel bij kan (om het id van een nieuw account te vinden):
    python3 instagram_post.py . --accounts

Omgevingsvariabelen:
    INSTAGRAM_TOKEN   sleutel uit het Meta App Dashboard (60 dagen geldig)
    BEELD_BASIS_URL   openbare map waar de JPEG's te vinden zijn, bv.
                      https://raw.githubusercontent.com/<eigenaar>/<repo>/main/<postmap>
                      Leeg = JPEG's tijdelijk bij Litterbox (1 uur) zetten.

Instagram aanvaardt alleen JPEG, beeldverhouding tussen 4:5 en 1.91:1, max. 8 MB,
max. 10 slides en 2200 tekens bijschrift. Elke stap wordt eerst gecontroleerd.
"""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

IG_API = "https://graph.instagram.com/v26.0"
FB_API = "https://graph.facebook.com/v26.0"
API = IG_API  # wordt in kies_api() gezet op basis van het soort sleutel
MAX_SLIDES = 10
MAX_BIJSCHRIFT = 2200
MAX_BYTES = 8 * 1024 * 1024


def fout(tekst):
    print(f"FOUT: {tekst}", file=sys.stderr)
    sys.exit(1)


def api(methode, pad, token, **params):
    params["access_token"] = token
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{pad}"
    if methode == "GET":
        req = urllib.request.Request(f"{url}?{data.decode()}")
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        tekst = e.read().decode(errors="replace")
        fout(f"Instagram API {methode} {pad}: HTTP {e.code}: {tekst}")


def api_probeer(pad, token, **params):
    """Zoals api(POST), maar geeft None terug in plaats van te stoppen bij een fout."""
    params["access_token"] = token
    req = urllib.request.Request(f"{API}/{pad}", data=urllib.parse.urlencode(params).encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        print(f"  API weigerde: HTTP {e.code}: {e.read().decode(errors='replace')}")
        return None


def kies_api(token):
    """Instagram-login-sleutels (IG...) gaan naar graph.instagram.com, Facebook-sleutels (EAA...) naar
    graph.facebook.com. Geeft het Instagram-account-id terug waarop gepost wordt."""
    global API
    if token.startswith("EAA"):
        API = FB_API
        ig_id = os.environ.get("IG_USER_ID", "").strip()
        if not ig_id:
            fout("Facebook-sleutel: IG_USER_ID ontbreekt")
        info = api("GET", ig_id, token, fields="username")
        return ig_id, info.get("username")
    API = IG_API
    ik = api("GET", "me", token, fields="user_id,username")
    return ik.get("user_id"), ik.get("username")


def accounts_tonen(token):
    """Toont de Facebook-pagina's en gekoppelde Instagram-accounts waar een EAA-sleutel bij kan."""
    global API
    if not token.startswith("EAA"):
        fout("--accounts werkt alleen met een Facebook-sleutel (EAA...)")
    API = FB_API
    r = api("GET", "me/accounts", token, fields="name,instagram_business_account{id,username}", limit="100")
    gevonden = False
    for p in r.get("data", []):
        ig = p.get("instagram_business_account") or {}
        if ig:
            gevonden = True
            print(f"Pagina {p.get('name')!r}: Instagram @{ig.get('username')} = id {ig.get('id')}")
        else:
            print(f"Pagina {p.get('name')!r}: geen Instagram-account gekoppeld")
    if not gevonden:
        print("Geen Instagram-account gevonden: is de pagina met het account toegewezen aan de system user?")


def slides_zoeken(map_):
    beelden = sorted(
        (p for p in map_.iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg") and p.name[0].isdigit()),
        key=lambda p: int(p.name.split("_")[0].split(".")[0]),
    )
    if not beelden:
        fout(f"geen genummerde afbeeldingen (1_*.png, ...) in {map_}")
    if len(beelden) > MAX_SLIDES:
        fout(f"{len(beelden)} slides, Instagram aanvaardt er max. {MAX_SLIDES}")
    return beelden


def naar_jpeg(beelden, uitmap):
    """Zet elke slide om naar JPEG (Instagram aanvaardt geen PNG) en controleert de verhouding."""
    from PIL import Image

    uitmap.mkdir(parents=True, exist_ok=True)
    jpegs = []
    for p in beelden:
        with Image.open(p) as im:
            b, h = im.size
            verhouding = b / h
            if not 0.8 - 0.005 <= verhouding <= 1.91 + 0.005:
                fout(f"{p.name} is {b}x{h}; Instagram wil een verhouding tussen 4:5 en 1.91:1")
            doel = uitmap / (p.stem + ".jpg")
            im.convert("RGB").save(doel, "JPEG", quality=92, optimize=True)
        if doel.stat().st_size > MAX_BYTES:
            fout(f"{doel.name} is groter dan 8 MB")
        print(f"  {p.name} -> {doel.name} ({b}x{h}, {doel.stat().st_size // 1024} KB)")
        jpegs.append(doel)
    return jpegs


def tags_lezen(map_, aantal):
    """Leest tags.json en geeft per slide (1..aantal) een lijst {username, x, y} terug."""
    import re

    pad = map_ / "tags.json"
    if not pad.exists():
        return {}
    try:
        ruw = json.loads(pad.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        fout(f"tags.json is geen geldige JSON: {e}")
    uit = {}
    for sleutel, lijst_ in ruw.items():
        if not str(sleutel).isdigit() or not 1 <= int(sleutel) <= aantal:
            fout(f"tags.json: slide {sleutel!r} bestaat niet (er zijn {aantal} slides)")
        tags = []
        for t in lijst_:
            t = {"username": t} if isinstance(t, str) else dict(t)
            naam = str(t.get("username", "")).lstrip("@").strip()
            if not re.fullmatch(r"[A-Za-z0-9._]{1,30}", naam):
                fout(f"tags.json: ongeldige Instagram-naam {naam!r}")
            x, y = float(t.get("x", 0.5)), float(t.get("y", 0.15))
            if not (0 <= x <= 1 and 0 <= y <= 1):
                fout(f"tags.json: x/y voor @{naam} moeten tussen 0 en 1 liggen")
            tags.append({"username": naam, "x": round(x, 3), "y": round(y, 3)})
        if len(tags) > 20:
            fout(f"tags.json: max. 20 tags per slide (slide {sleutel})")
        uit[int(sleutel)] = tags
    return uit


def litterbox(pad):
    """Zet een bestand 1 uur openbaar online bij Litterbox en geef de URL terug."""
    import subprocess

    r = subprocess.run(
        ["curl", "-sS", "--fail", "-F", "reqtype=fileupload", "-F", "time=1h",
         "-F", f"fileToUpload=@{pad}", "https://litterbox.catbox.moe/resources/internals/api.php"],
        capture_output=True, text=True, timeout=120,
    )
    url = r.stdout.strip()
    if r.returncode != 0 or not url.startswith("https://"):
        fout(f"upload naar Litterbox mislukt: {r.stderr or r.stdout}")
    return url


def wacht_op_url(url, pogingen=30):
    """Wacht tot een openbare URL echt een afbeelding geeft (raw.githubusercontent cachet even)."""
    for _ in range(pogingen):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=20) as r:
                if r.status == 200 and r.headers.get("Content-Type", "").startswith("image/"):
                    return
        except urllib.error.URLError:
            pass
        time.sleep(5)
    fout(f"{url} is niet openbaar bereikbaar als afbeelding")


def wacht_op_container(cid, token):
    for _ in range(30):
        st = api("GET", cid, token, fields="status_code,status")
        code = st.get("status_code")
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            fout(f"container {cid}: {st}")
        time.sleep(4)
    fout(f"container {cid} werd niet klaar")


def verhaal_tags(tags):
    """Alle getagde accounts van de post, elk één keer, in volgorde van de slides (zonder plek: hoeft niet bij verhalen)."""
    namen = []
    for _, lijst_ in sorted(tags.items()):
        for t in lijst_:
            if t["username"].lower() not in (n.lower() for n in namen):
                namen.append(t["username"])
    if len(namen) > 20:
        print(f"  LET OP: {len(namen)} accounts, alleen de eerste 20 worden in het verhaal vermeld")
    return namen[:20]


def verhaal_container(ig_id, token, url, namen):
    """Maakt de verhaal-container klaar; None als Instagram hem weigert (bv. door een tag)."""
    extra = {"user_tags": json.dumps([{"username": n} for n in namen])} if namen else {}
    c = api_probeer(f"{ig_id}/media", token, media_type="STORIES", image_url=url, **extra)
    if not c:
        return None
    try:
        wacht_op_container(c["id"], token)
    except SystemExit:
        return None
    return c["id"]


def verhaal(map_, ig_id, account, token, publiceer):
    import verhaal as tekening

    beelden = slides_zoeken(map_)
    taal = "fr" if map_.name == "fr" else "nl"
    jpg = tekening.maak(beelden[0], map_ / "jpg" / "verhaal.jpg", account, taal, len(beelden))
    if jpg.stat().st_size > MAX_BYTES:
        fout(f"{jpg.name} is groter dan 8 MB")
    print(f"Verhaal: {jpg} ({jpg.stat().st_size // 1024} KB)")
    namen = verhaal_tags(tags_lezen(map_, len(beelden)))
    print("  vermeld: " + (", ".join(f"@{n}" for n in namen) or "niemand"))
    if not publiceer:
        print("Proefdraai: verhaal in orde, niets geplaatst.")
        return
    basis = os.environ.get("BEELD_BASIS_URL", "").rstrip("/")
    url = f"{basis}/jpg/{jpg.name}" if basis else litterbox(jpg)
    wacht_op_url(url)
    container = verhaal_container(ig_id, token, url, namen)
    if not container and namen:
        print("  verhaal met tags geweigerd: opnieuw zonder tags")
        container = verhaal_container(ig_id, token, url, [])
    if not container:
        fout("Instagram weigerde het verhaal")
    post = api("POST", f"{ig_id}/media_publish", token, creation_id=container)
    link = f"id {post['id']}"
    try:  # het verhaal staat al online: een fout bij de link mag niets meer doen mislukken
        link = api("GET", post["id"], token, fields="permalink").get("permalink") or link
    except (SystemExit, OSError):
        pass
    print(f"Verhaal geplaatst: {link}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("postmap")
    ap.add_argument("--alleen-sleutel", action="store_true", help="alleen controleren of de sleutel werkt")
    ap.add_argument("--accounts", action="store_true", help="Instagram-accounts tonen waar de sleutel bij kan")
    ap.add_argument("--publiceer", action="store_true", help="echt posten (zonder: alleen proefdraai)")
    ap.add_argument("--verhaal", action="store_true", help="het verhaal (story) bij deze post, niet de post zelf")
    args = ap.parse_args()

    token = os.environ.get("INSTAGRAM_TOKEN", "").strip()
    if not token:
        fout("INSTAGRAM_TOKEN ontbreekt")
    if args.accounts:
        accounts_tonen(token)
        return
    map_ = Path(args.postmap)
    if not map_.is_dir():
        fout(f"map {map_} bestaat niet")

    bijschrift_pad = map_ / "bijschrift.txt"
    if not args.alleen_sleutel and not bijschrift_pad.exists():
        fout("bijschrift.txt ontbreekt")
    bijschrift = bijschrift_pad.read_text(encoding="utf-8").strip() if bijschrift_pad.exists() else ""
    if len(bijschrift) > MAX_BIJSCHRIFT:
        fout(f"bijschrift is {len(bijschrift)} tekens, max. {MAX_BIJSCHRIFT}")
    if bijschrift.count("#") > 30:
        fout("meer dan 30 hashtags")

    ig_id, naam = kies_api(token)
    print(f"Account: @{naam} ({ig_id}) via {API}")
    if args.alleen_sleutel:
        return

    if args.verhaal:
        verhaal(map_, ig_id, naam, token, args.publiceer)
        return

    beelden = slides_zoeken(map_)
    if map_.name == "fr":
        nl = slides_zoeken(map_.parent)
        if len(nl) != len(beelden):
            fout(f"Franse versie heeft {len(beelden)} slides, de Nederlandse {len(nl)}")
    print(f"{len(beelden)} slide(s):")
    jpegs = naar_jpeg(beelden, map_ / "jpg")
    print(f"Bijschrift ({len(bijschrift)} tekens):\n---\n{bijschrift}\n---")
    per_slide = {}
    for i in range(1, len(beelden) + 1):
        p = map_ / f"bijschrift_slide_{i}.txt"
        if p.exists():
            t = p.read_text(encoding="utf-8").strip()
            if len(t) > MAX_BIJSCHRIFT:
                fout(f"{p.name} is {len(t)} tekens, max. {MAX_BIJSCHRIFT}")
            per_slide[i] = t
            print(f"Bijschrift slide {i} ({len(t)} tekens)")
    tags = tags_lezen(map_, len(jpegs))
    for nr, lijst_ in sorted(tags.items()):
        print(f"  tags slide {nr}: " + ", ".join(f"@{t['username']}" for t in lijst_))

    if not args.publiceer:
        print("Proefdraai: alles in orde, niets gepost.")
        return

    basis = os.environ.get("BEELD_BASIS_URL", "").rstrip("/")
    urls = []
    for j in jpegs:
        url = f"{basis}/jpg/{urllib.parse.quote(j.name)}" if basis else litterbox(j)
        wacht_op_url(url)
        urls.append(url)
        print(f"  openbaar: {url}")

    if len(urls) == 1:
        extra = {"user_tags": json.dumps(tags[1])} if tags.get(1) else {}
        c = api("POST", f"{ig_id}/media", token, image_url=urls[0], caption=bijschrift, **extra)
        container = c["id"]
    else:
        kinderen = []
        for i, url in enumerate(urls, 1):
            extra = {"user_tags": json.dumps(tags[i])} if tags.get(i) else {}
            k = None
            if i in per_slide:
                k = api_probeer(f"{ig_id}/media", token, image_url=url, is_carousel_item="true",
                                caption=per_slide[i], **extra)
                print(f"  slide {i}: bijschrift per slide {'aanvaard door API' if k else 'geweigerd, zonder verder'}")
            if not k:
                k = api("POST", f"{ig_id}/media", token, image_url=url, is_carousel_item="true", **extra)
            wacht_op_container(k["id"], token)
            kinderen.append(k["id"])
        c = api("POST", f"{ig_id}/media", token, media_type="CAROUSEL", children=",".join(kinderen), caption=bijschrift)
        container = c["id"]
    wacht_op_container(container, token)

    post = api("POST", f"{ig_id}/media_publish", token, creation_id=container)
    info = api("GET", post["id"], token, fields="permalink,timestamp")
    print(f"Gepost: {info.get('permalink')} ({info.get('timestamp')})")
    if per_slide and len(urls) > 1:
        try:
            kids = api("GET", f"{post['id']}/children", token, fields="id,caption")
            for n, kid in enumerate(kids.get("data", []), 1):
                print(f"  controle slide {n}: caption={kid.get('caption')!r}")
        except SystemExit:
            print("  controle van de bijschriften per slide lukte niet (post staat wel online)")
    uit = os.environ.get("GITHUB_STEP_SUMMARY")
    if uit:
        with open(uit, "a", encoding="utf-8") as f:
            f.write(f"Gepost op Instagram: {info.get('permalink')}\n")


if __name__ == "__main__":
    main()
