"""Die Oberfläche der Video-Pipeline, ergänzt um die Kampagnen-Schritte. Gleicher Port, gleiche Projekte."""

import hashlib
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HIER = Path(__file__).resolve().parent
# Ändert sich das Paket, startet /reel eine laufende Oberfläche von selbst neu.
FASSUNG = hashlib.sha1(b"".join(d.read_bytes() for d in sorted(HIER.glob("*.py")))).hexdigest()[:12]


def handler(server):
    """Leitet den Handler der Pipeline ab: hängt Skript und Stil an und kennt /reel.json."""
    class ReelHandler(server.Handler):
        def _senden(self, typ, body):
            self.send_response(200)
            self.send_header("Content-Type", typ)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def _get(self, pfad, teile):
            if pfad == "/reel.json":
                return self._antwort(200, {"reel": FASSUNG})
            # Angehängt statt nachgeladen: So kennt die Oberfläche die neuen Schritte schon beim ersten Zeichnen.
            for name, typ in (("app.js", "text/javascript"), ("style.css", "text/css")):
                if pfad == "/" + name:
                    eigene = HIER / "ui" / name.replace("app", "reel").replace("style", "reel")
                    return self._senden(typ + "; charset=utf-8", (server.UI / name).read_bytes() + b"\n" + eigene.read_bytes())
            return super()._get(pfad, teile)
    return ReelHandler


def laufen(server, port):
    from http.server import ThreadingHTTPServer
    with ThreadingHTTPServer(("127.0.0.1", port), handler(server)) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass


def _fassung(port):
    import http.client
    v = http.client.HTTPConnection("127.0.0.1", port, timeout=0.5)
    try:
        v.request("GET", "/reel.json")
        a = v.getresponse()
        return json.loads(a.read(1000)).get("reel") if a.status == 200 else None
    except (OSError, ValueError, http.client.HTTPException):
        return None
    finally:
        v.close()


def starten(kern, pipeline):
    """Startet die Oberfläche oder findet die laufende. Gibt (Adresse, neu gestartet) zurück."""
    heim = kern.video_home()
    heim.mkdir(parents=True, exist_ok=True)
    meta = heim / ".server.json"
    port = kern.config()["port"]
    info = pipeline._server_info(meta)
    if info:
        if _fassung(info["port"]) == FASSUNG:
            return "http://127.0.0.1:{}/".format(info["port"]), False
        # Es läuft die Oberfläche ohne Kampagnen. _server_info hat geprüft, dass es wirklich unsere ist.
        port = info["port"]
        os.kill(info["pid"], signal.SIGTERM)
        _warten(lambda: not _belegt(port), 5)
    if _belegt(port):
        raise kern.PipelineFehler("Port {} ist belegt, aber nicht von der Video-Pipeline. Beende das Programm dort "
                                  "oder ändere „port“ in config.json der Pipeline.".format(port))
    protokoll = heim / ".server.log"
    with protokoll.open("ab") as datei:
        prozess = subprocess.Popen([sys.executable, str(HIER / "reel.py"), "server", "--port", str(port)],
                                   stdin=subprocess.DEVNULL, stdout=datei, stderr=subprocess.STDOUT, start_new_session=True)
    if not _warten(lambda: prozess.poll() is not None or _fassung(port) == FASSUNG, 8) or prozess.poll() is not None:
        if prozess.poll() is None:
            prozess.terminate()
        raise kern.PipelineFehler("Die Oberfläche konnte nicht starten. Details: {}".format(protokoll))
    fd, temp = tempfile.mkstemp(prefix=".server-", dir=str(heim))
    with os.fdopen(fd, "w", encoding="utf-8") as datei:
        json.dump({"pid": prozess.pid, "port": port}, datei)
    os.replace(temp, str(meta))
    return "http://127.0.0.1:{}/".format(port), True


def _belegt(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except OSError:
        return False


def _warten(fertig, sekunden):
    ende = time.monotonic() + sekunden
    while time.monotonic() < ende:
        if fertig():
            return True
        time.sleep(0.1)
    return False
