"""Offline tests voor het verhaal: python3 -m unittest discover -s tests (er gaat niets naar Instagram)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import instagram_post as ip  # noqa: E402
import verhaal  # noqa: E402


class Verhaal(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.map = Path(tmp.name)
        for n in (1, 2):
            Image.new("RGB", (1080, 1350), (20, 20, 20)).save(self.map / f"{n}_x.png")
        (self.map / "tags.json").write_text(json.dumps({"1": ["a", "b"], "2": ["B", "c"]}))

    def plaats(self, container):
        """Draait het plaatsen met een nagemaakte API; geeft de verzoeken en het aantal publicaties terug."""
        verzoeken, publicaties = [], []

        def api(methode, pad, token, **p):
            if pad.endswith("media_publish"):
                publicaties.append(p)
                return {"id": "9"}
            return {"permalink": "https://instagram.com/stories/x/9"}

        def probeer(pad, token, **p):
            verzoeken.append(p)
            return container(p)

        with mock.patch.multiple(ip, api=api, api_probeer=probeer, wacht_op_url=lambda u: None,
                                 wacht_op_container=lambda c, t: None), \
                mock.patch.dict(os.environ, {"BEELD_BASIS_URL": "https://x/map"}):
            ip.verhaal(self.map, "1", "test", "tok", True)
        return verzoeken, publicaties

    def test_formaat_en_tags(self):
        verzoeken, publicaties = self.plaats(lambda p: {"id": "5"})
        with Image.open(self.map / "jpg" / "verhaal.jpg") as im:
            self.assertEqual((im.size, im.format), ((1080, 1920), "JPEG"))
        self.assertEqual(verzoeken[0]["media_type"], "STORIES")
        self.assertEqual(verzoeken[0]["image_url"], "https://x/map/jpg/verhaal.jpg")
        self.assertEqual([t["username"] for t in json.loads(verzoeken[0]["user_tags"])], ["a", "b", "c"])
        self.assertEqual(len(publicaties), 1)

    def test_tags_geweigerd_dan_zonder(self):
        verzoeken, publicaties = self.plaats(lambda p: None if "user_tags" in p else {"id": "5"})
        self.assertEqual(["user_tags" in v for v in verzoeken], [True, False])
        self.assertEqual(len(publicaties), 1)

    def test_helemaal_geweigerd(self):
        with self.assertRaises(SystemExit):
            self.plaats(lambda p: None)

    def test_proefdraai_plaatst_niets(self):
        with mock.patch.object(ip, "api", side_effect=AssertionError), \
                mock.patch.object(ip, "api_probeer", side_effect=AssertionError):
            ip.verhaal(self.map, "1", "test", "tok", False)

    def test_swipevak_weg_maar_gemarkeerde_rij_blijft(self):
        kleur = verhaal._rgb(json.loads((verhaal.HIER / "verhaal.json").read_text())["scorekaart"])
        for links, weg in ((610, True), (72, False)):
            slide = Image.new("RGB", (1080, 1350), (20, 20, 20))
            slide.paste(kleur, (links, 1230, 1009, 1291))
            self.assertEqual(verhaal.zonder_swipe(slide, kleur).getpixel((900, 1260)) != kleur, weg)


if __name__ == "__main__":
    unittest.main()
