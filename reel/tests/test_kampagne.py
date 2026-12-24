"""Eine ganze Kampagne gegen die echte Video-Pipeline. Läuft nur, wenn sie da ist (REEL_PIPELINE oder ~/claude-videos/pipeline)."""

import copy
import http.client
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

PAKET = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PAKET / "motor"))
import basis  # noqa: E402


def beispiel(name):
    return json.loads((PAKET / "beispiel" / (name + ".json")).read_text(encoding="utf-8"))


@unittest.skipUnless((basis.ordner() / "kern.py").is_file(), "Video-Pipeline nicht vorhanden")
class Kampagne(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import kampagne
        cls.k = kampagne
        cls.kern, cls.server, _ = basis.laden()
        kampagne.anschliessen(cls.kern)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        alt = os.environ.get("VIDEO_HOME")
        self.addCleanup(lambda: os.environ.pop("VIDEO_HOME", None) if alt is None else os.environ.__setitem__("VIDEO_HOME", alt))
        os.environ["VIDEO_HOME"] = self.temp.name
        self.slug = self.k.neu("Kassenheft", str(PAKET / "beispiel" / "repo"))

    def schritt(self, name, auswahl=None):
        self.kern.start(self.slug, name)
        self.kern.abgeben(self.slug, name, beispiel(name))
        for pruefer in self.k.STANDARD[name]["pruefer"]:
            self.kern.pruefung(self.slug, name, pruefer, {"agent": pruefer, "note": 8, "urteil": "gut", "zusammenfassung": "Passt.", "befunde": []})
        self.kern.vorlegen(self.slug, name)
        self.kern.reaktion(self.slug, name, "freigabe", auswahl=auswahl)

    def bis_skripte(self):
        for name, wahl in (("produkt", None), ("painpoints", "P1,P2"), ("ideen", ["I1", "I3"]), ("keywords", None), ("skripte", "R1,R2")):
            self.schritt(name, wahl)

    def test_mehrfachauswahl(self):
        self.schritt("produkt")
        self.schritt("painpoints", "P2,P1")
        self.assertEqual([p["id"] for p in self.k.gewaehlt(self.slug, "painpoints")], ["P1", "P2"])

    def test_freigabe_braucht_vorhandene_auswahl(self):
        self.schritt("produkt")
        for wahl in (None, "P9"):
            with self.assertRaises(self.kern.PipelineFehler):
                self.schritt("painpoints", wahl)

    def test_videos_gehen_bei_der_stimme_weiter(self):
        self.bis_skripte()
        erste = self.k.videos(self.slug)
        self.assertEqual([v["neu"] for v in erste], [True, True])
        self.assertEqual([v["neu"] for v in self.k.videos(self.slug)], [False, False])
        stand = self.kern.stand(erste[0]["slug"])[0]
        self.assertEqual(stand["schritt"], "stimme")
        hinweise = [s for s in self.kern.projekt(erste[0]["slug"])["schritte"] if s["id"] == "skript"][0]["versionen"][0]["inhalt"]["hinweise"]
        self.assertIn("KI-Label an", hinweise[0])

    def test_aenderung_vorn_macht_spaeteres_veraltet(self):
        self.bis_skripte()
        self.kern.reaktion(self.slug, "painpoints", "feedback", text="P3 dazu")
        status = {s["id"]: s["status"] for s in self.kern.projekt(self.slug)["schritte"]}
        self.assertEqual([status[s] for s in ("produkt", "painpoints", "ideen", "skripte")], ["freigegeben", "feedback", "veraltet", "veraltet"])

    def test_pflichtfelder(self):
        for name, liste, feld in (("ideen", "ideen", "reihe"), ("skripte", "skripte", "kennzeichnung"), ("skripte", "skripte", "produkt_ab_satz")):
            daten = copy.deepcopy(beispiel(name))
            del daten[liste][0][feld]
            with self.assertRaises(self.kern.PipelineFehler):
                self.kern._inhalt_pruefen(name, daten)
        self.kern._inhalt_pruefen("auswertung", beispiel("auswertung"))

    def test_kampagne_zur_repo_wiederfinden(self):
        self.assertEqual(self.k.zu_repo(str(PAKET / "beispiel" / "repo")), [self.slug])
        self.assertEqual(self.k.zu_repo(self.temp.name), [])

    def test_mehrere_produkte_in_einer_repo(self):
        repo = Path(self.temp.name, "mono")
        for ordner in ("apps/a/src", "apps/b"):
            (repo / ordner).mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        (repo / "README.md").write_text("mono", encoding="utf-8")
        (repo / "apps/a/package.json").write_text("{}", encoding="utf-8")
        (repo / "apps/b/README.md").write_text("b", encoding="utf-8")
        ordner = [self.k.repo_kennung(str(repo / o))["ordner"] for o in ("apps/a/src", "apps/a", "apps/b", "apps", ".")]
        self.assertEqual(ordner, ["apps/a", "apps/a", "apps/b", ".", "."])
        a = self.k.neu("A", str(repo / "apps/a"))
        self.assertEqual(self.k.zu_repo(str(repo / "apps/a/src")), [a])
        self.assertEqual(self.k.zu_repo(str(repo / "apps/b")), [])

    def test_umgezogene_repo_macht_belege_nicht_falsch(self):
        inhalt = beispiel("produkt")
        self.assertEqual(self.k.anreichern("produkt", inhalt, "/gibt/es/nicht")["belege"], inhalt["belege"])
        self.assertEqual(self.k.anreichern("produkt", inhalt, str(PAKET / "beispiel" / "repo"))["belege"][0]["stand"], "belegt")

    def test_remote_ohne_zugangsdaten(self):
        repo = Path(self.temp.name, "r")
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "remote", "add", "origin", "https://nutzer:geheim@example.com/a/b.git"], check=True)
        self.assertEqual(self.k.repo_kennung(str(repo))["remote"], "https://example.com/a/b")

    def test_oberflaeche_liefert_ergaenzung(self):
        import dienst
        from http.server import ThreadingHTTPServer
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), dienst.handler(self.server))
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()

        def holen(pfad):
            v = http.client.HTTPConnection("127.0.0.1", httpd.server_address[1], timeout=5)
            v.request("GET", pfad)
            return v.getresponse().read().decode("utf-8")
        self.assertIn("MEHRFACH", holen("/app.js"))
        self.assertIn(".reel-karten", holen("/style.css"))
        self.assertEqual(json.loads(holen("/reel.json"))["reel"], dienst.FASSUNG)

    def test_video_pipeline_bleibt_wie_sie_war(self):
        slug = self.kern.neu("Ein Video")
        self.assertEqual(self.kern.stand(slug)[0]["schritt"], "idee")


if __name__ == "__main__":
    unittest.main()
