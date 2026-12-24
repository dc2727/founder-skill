"""Findet die vorhandene Video-Pipeline und lädt sie, ohne eine Datei darin zu ändern."""

import importlib
import os
import sys
from pathlib import Path

# Was die Erweiterung in der Pipeline braucht. Fehlt etwas, hat sich die Pipeline geändert.
ANSCHLUSS = {
    "kern": ("SCHRITTE", "PipelineFehler", "config", "video_home", "neu", "start", "abgeben", "vorlegen", "reaktion",
             "projekt", "stand", "optionen", "einstellungen", "_inhalt_pruefen", "_sperre", "_lesen", "_speichern",
             "_loggen", "_schritt", "_versionspfad", "_spaetere_veralten", "_jetzt", "_kopf"),
    "server": ("Handler", "UI", "erzeuge_server"),
    "pipeline": ("main", "_server_info", "_server_antwortet"),
}


class BasisFehlt(Exception):
    pass


def ordner():
    return Path(os.environ.get("REEL_PIPELINE") or "~/claude-videos/pipeline").expanduser().resolve()


def laden():
    """Gibt (kern, server, pipeline) der installierten Video-Pipeline zurück."""
    pfad = ordner()
    if not (pfad / "kern.py").is_file():
        raise BasisFehlt(
            "Die Video-Pipeline wurde nicht gefunden: {}\n"
            "Liegt sie woanders, setz REEL_PIPELINE auf ihren Ordner. Ohne sie laufen Recherche und Skripte "
            "trotzdem, nur ohne Oberfläche und Video (siehe README, Abschnitt Ohne Pipeline).".format(pfad))
    if str(pfad) not in sys.path:
        sys.path.insert(0, str(pfad))
    module = []
    for name, teile in ANSCHLUSS.items():
        modul = importlib.import_module(name)
        fehlt = [t for t in teile if not hasattr(modul, t)]
        if fehlt:
            raise BasisFehlt("Die Pipeline in {} hat sich geändert: In {}.py fehlt {}. "
                             "Pass reel/motor/basis.py an.".format(pfad, name, ", ".join(fehlt)))
        module.append(modul)
    return tuple(module)
