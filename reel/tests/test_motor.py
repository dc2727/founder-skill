"""Tests ohne Netz und ohne Video-Pipeline."""

import ast
import copy
import io
import json
import re
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

PAKET = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PAKET / "motor"))
import belege  # noqa: E402
import kampagne  # noqa: E402
import messung  # noqa: E402
import reel  # noqa: E402
import suche  # noqa: E402


def beispiel(name):
    return json.loads((PAKET / "beispiel" / (name + ".json")).read_text(encoding="utf-8"))


def befehl(*argv):
    aus = io.StringIO()
    with redirect_stdout(aus):
        code = reel.main(list(argv))
    return code, aus.getvalue()


class Skript(unittest.TestCase):
    def setUp(self):
        self.r = copy.deepcopy(beispiel("skripte")["skripte"][0])

    def funde(self):
        return [(f["schwere"], f["ziel"]) for f in messung.skript_pruefen(self.r)]

    def test_beispiele_sind_sauber(self):
        for r in beispiel("skripte")["skripte"]:
            self.assertEqual(messung.skript_pruefen(r), [])

    def test_zu_viele_woerter(self):
        self.r["dauer_s"] = 12
        self.assertIn(("wichtig", "Skript R1"), self.funde())

    def test_werbesprache_unbelegtes_und_falscher_kunde(self):
        for text in ("Das ist einfach revolutionär.", "So sparst du dir zwei Stunden.", "In Sekunden erledigt.",
                     "Neulich ist es passiert: Ich habe diese App gefunden."):
            self.r["saetze"][4]["text"] = text
            self.assertIn(("wichtig", "Skript R1 Satz 5"), self.funde(), text)

    def test_koeder_ist_wichtig_stichwort_nur_tipp(self):
        self.r["saetze"][9]["text"] = "Kommentiere jetzt JA."
        self.assertIn(("wichtig", "Skript R1 Satz 10"), self.funde())
        self.r["saetze"][9]["text"] = "Kommentiere Kasse, dann schicke ich dir den Link."
        self.assertIn(("tipp", "Skript R1 Satz 10"), self.funde())
        self.r["saetze"][9]["text"] = "An welchem Tag hast du aufgehört?"
        self.assertNotIn("Skript R1 Satz 10", [z for _, z in self.funde()])

    def test_hashtag_grenze(self):
        self.r["beitragstext"] += " #a #b #c #d"
        self.assertIn(("wichtig", "Skript R1 Beitragstext"), self.funde())

    def test_produkt_bei_ziel_handlung_frueh(self):
        self.r["ziel"] = "handlung"
        self.assertIn(("wichtig", "Skript R1 Satz 5"), self.funde())

    def test_leerer_einstieg_und_fehlendes_keyword(self):
        self.r["saetze"][0]["text"] = "Hallo zusammen, heute geht es um Geld."
        self.r["keyword"] = "steuererklärung"
        funde = self.funde()
        self.assertIn(("wichtig", "Skript R1 Satz 1"), funde)
        self.assertIn(("wichtig", "Skript R1"), funde)

    def test_keyword_gebeugt(self):
        self.assertTrue(messung._enthaelt("Wer Haushaltsbücher führt und Kassenbons sammelt", "kassenbon"))


class Punkte(unittest.TestCase):
    def test_ohne_zwei_quellen_gedeckelt(self):
        p = {"werte": dict(haeufigkeit=5, schmerz=5, zahlung=5, zeigbar=5), "zitate": [{"text": "a", "quelle": "https://x.de/1"}, {"text": "b", "quelle": "https://x.de/1#k"}]}
        self.assertEqual(messung.painpoint_punkte(p), 60)
        p["zitate"][1]["quelle"] = "https://y.de"
        self.assertEqual(messung.painpoint_punkte(p), 100)


class Zahlen(unittest.TestCase):
    @staticmethod
    def reels(a, b, n, **mehr):
        return [dict(id="{}{}".format(g, i), plattform="instagram", hook_art=g, aufrufe=w + i, alter_tage=9, **mehr)
                for g, w in (("moment", a), ("aussage", b)) for i in range(n)]

    def urteil(self, reels):
        return messung.vergleich(reels, "hook_art")[0]

    def test_wenige_reels_ergeben_nie_ein_muster(self):
        v = self.urteil(self.reels(9000, 300, 2))
        self.assertEqual((v["staerke"], v["fehlen"]), ("offen", 6))

    def test_grenzen(self):
        self.assertEqual(self.urteil(self.reels(3500, 1000, 8))["staerke"], "muster")
        self.assertEqual(self.urteil(self.reels(2000, 1000, 8))["staerke"], "hinweis")
        self.assertEqual(self.urteil(self.reels(1100, 1000, 8))["staerke"], "gleich")

    def test_bezahlt_und_zu_jung_zaehlen_nicht(self):
        reels = self.reels(3500, 1000, 8)
        for r in reels[:8]:
            r["alter_tage"] = 3
        self.assertEqual(len(self.urteil(reels)["gruppen"]), 1)
        for r in reels:
            r["bezahlt"] = True
        self.assertEqual(messung.vergleich(reels, "hook_art"), [])

    def test_fehlende_zahl_bleibt_leer(self):
        r = messung.reel_rechnen({"id": "R1", "aufrufe": 1000, "geteilt": 5})
        self.assertEqual(r["raten"]["geteilt_je_1000"], 5.0)
        self.assertIsNone(r["raten"]["klicks_je_1000"])
        self.assertIsNone(r["raten"]["gesehen_prozent"])

    def test_csv_mit_komma(self):
        code, aus = befehl("zahlen", str(PAKET / "beispiel" / "zahlen.csv"))
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(aus)[0]["raten"]["gesehen_prozent"], 58)


class Belege(unittest.TestCase):
    REPO = PAKET / "beispiel" / "repo"

    def test_beispiel_ist_belegt(self):
        self.assertEqual({b["stand"] for b in belege.pruefen(beispiel("produkt"), self.REPO)}, {"belegt"})

    def test_erfunden_verschoben_und_ausserhalb(self):
        b = {"quelle": "README.md:1", "wortlaut": "Miete und andere feste Kosten"}
        self.assertEqual(belege.stand(b, self.REPO), "verschoben")
        self.assertEqual(belege.stand(dict(b, wortlaut="spart 200 Euro"), self.REPO), "fehlt")
        self.assertEqual(belege.stand(dict(b, quelle="../produkt.json"), self.REPO), "fehlt")
        self.assertEqual(belege.stand(dict(b, wortlaut=""), self.REPO), "ungeprueft")
        self.assertEqual(belege.stand({"quelle": "https://example.com"}, self.REPO), "extern")


class Suche(unittest.TestCase):
    def setUp(self):
        self.pause, suche.PAUSE_S = suche.PAUSE_S, 0

    def tearDown(self):
        suche.PAUSE_S = self.pause

    def test_standard_fragt_google_nicht(self):
        gefragt = []
        suche.vorschlaege(["kassenbon"], holen=lambda q, a, s, l: gefragt.append(q) or [])
        self.assertEqual(set(gefragt), {"duckduckgo"})

    def test_rauschen_raus_und_nach_absage_schluss(self):
        ergebnis = suche.vorschlaege(["kassenbon"], holen=lambda q, a, s, l: ["Kassenbons entsorgen", "Kastanien rösten"])
        self.assertEqual([v["begriff"] for v in ergebnis["vorschlaege"]], ["kassenbons entsorgen"])
        gefragt = []

        def absage(q, a, s, l):
            gefragt.append(a)
            raise OSError("HTTP Error 429")
        self.assertIn("duckduckgo", suche.vorschlaege(["a", "b"], holen=absage)["nicht_erreichbar"])
        self.assertEqual(len(gefragt), 1)


class Paket(unittest.TestCase):
    def test_python_39(self):
        for datei in (PAKET / "motor").glob("*.py"):
            ast.parse(datei.read_text(encoding="utf-8"), feature_version=(3, 9))

    def test_kopf_stimmt_mit_ort_ueberein(self):
        for datei in list(PAKET.glob("skills/*/SKILL.md")) + list(PAKET.glob("agents/*.md")):
            name = datei.parent.name if datei.name == "SKILL.md" else datei.stem
            text = datei.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\nname: {}\ndescription: ".format(name)), datei)

    def test_alle_genannten_skills_und_pruefer_gibt_es(self):
        basis_pruefer = {"video-zuschauer", "video-hook", "video-fakten", "video-sprache"}
        basis_skills = {"konzept-geschichte", "konzept-mythos"}
        for schritt in kampagne.STANDARD.values():
            for name in schritt["pruefer"]:
                self.assertTrue(name in basis_pruefer or (PAKET / "agents" / (name + ".md")).is_file(), name)
            for name in schritt["skills"]:
                self.assertTrue(name in basis_skills or (PAKET / "skills" / name / "SKILL.md").is_file(), name)

    def test_verweise_auf_dateien(self):
        for datei in list(PAKET.glob("skills/*/SKILL.md")) + list(PAKET.glob("agents/*.md")):
            for pfad in re.findall(r"<paket>/((?:wissen|beispiel|motor|agents)/[\w./-]*\w)", datei.read_text(encoding="utf-8")):
                self.assertTrue((PAKET / pfad).exists(), "{}: {}".format(datei, pfad))

    def test_quellen_der_beispiel_repo(self):
        code, aus = befehl("quellen", "--repo", str(PAKET / "beispiel" / "repo"))
        self.assertEqual(code, 0)
        self.assertEqual([q["datei"] for q in json.loads(aus)], ["README.md", "docs/datenschutz.md", "src/preise.ts"])


if __name__ == "__main__":
    unittest.main()
