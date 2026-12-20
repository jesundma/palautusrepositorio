import contextlib
import io
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from kivi_paperi_sakset import (
    VOITTO_ERO_VAHINTAAN,
    VOITTO_RAJA_MINIMI,
)
from pelitehdas import luo_peli
from tuomari import Tuomari


STATIC_DIR = Path(__file__).parent / "static"
PELIKOODIT = {"pvp": "a", "easy": "b", "smart": "c"}
SIIRROT = {"k", "p", "s"}
PELIT = {}


class PeliPaattynyt(Exception):
    pass


class Pelitila:
    def __init__(self, pelimuoto):
        if pelimuoto not in PELIKOODIT:
            raise ValueError("Tuntematon pelimuoto.")

        self.pelimuoto = pelimuoto
        self.peli = luo_peli(PELIKOODIT[pelimuoto])
        self.peli._aloita_peli()
        self.tuomari = Tuomari()
        self.kierrokset = []

    def pelaa_kierros(self, ekan_siirto, tokan_siirto=None):
        if self._voittaja() is not None:
            raise PeliPaattynyt("Peli on jo päättynyt.")

        if ekan_siirto not in SIIRROT:
            raise ValueError("Valitse siirroksi k, p tai s.")

        if self.pelimuoto == "pvp":
            if tokan_siirto not in SIIRROT:
                raise ValueError("Toisen pelaajan siirron tulee olla k, p tai s.")
        else:
            if tokan_siirto is not None:
                raise ValueError("Tietokone valitsee toisen siirron.")
            with contextlib.redirect_stdout(io.StringIO()):
                tokan_siirto = self.peli._toisen_siirto(ekan_siirto)

        tasapelit = self.tuomari.tasapelit
        ekan_pisteet = self.tuomari.ekan_pisteet
        tokan_pisteet = self.tuomari.tokan_pisteet
        self.tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)

        if self.tuomari.tasapelit > tasapelit:
            tulos = "tie"
        elif self.tuomari.ekan_pisteet > ekan_pisteet:
            tulos = "win"
        else:
            tulos = "loss"

        self.kierrokset.append({
            "player": ekan_siirto,
            "opponent": tokan_siirto,
            "result": tulos,
        })
        return self.tila()

    def tila(self):
        voittaja = self._voittaja()
        return {
            "mode": self.pelimuoto,
            "rounds": len(self.kierrokset),
            "finished": voittaja is not None,
            "winner": voittaja,
            "score": {
                "player": self.tuomari.ekan_pisteet,
                "opponent": self.tuomari.tokan_pisteet,
                "ties": self.tuomari.tasapelit,
            },
            "history": list(reversed(self.kierrokset)),
        }

    def _voittaja(self):
        if (
            self.tuomari.ekan_pisteet >= VOITTO_RAJA_MINIMI
            and self.tuomari.ekan_pisteet - self.tuomari.tokan_pisteet
            >= VOITTO_ERO_VAHINTAAN
        ):
            return "player"
        if (
            self.tuomari.tokan_pisteet >= VOITTO_RAJA_MINIMI
            and self.tuomari.tokan_pisteet - self.tuomari.ekan_pisteet
            >= VOITTO_ERO_VAHINTAAN
        ):
            return "opponent"
        return None


class Pelipalvelin(BaseHTTPRequestHandler):
    def do_GET(self):
        polku = urlsplit(self.path).path
        tiedostot = {
            "/": ("index.html", "text/html; charset=utf-8"),
            "/style.css": ("style.css", "text/css; charset=utf-8"),
            "/app.js": ("app.js", "text/javascript; charset=utf-8"),
        }
        tiedosto = tiedostot.get(polku)
        if tiedosto is None:
            self._send_json(404, {"error": "Sivua ei löydy."})
            return

        nimi, sisaltotyyppi = tiedosto
        sisalto = (STATIC_DIR / nimi).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", sisaltotyyppi)
        self.send_header("Content-Length", str(len(sisalto)))
        self.end_headers()
        self.wfile.write(sisalto)

    def do_POST(self):
        polku = urlsplit(self.path).path
        try:
            data = self._read_json()
            if polku == "/api/games":
                pelitila = Pelitila(data.get("mode"))
                pelin_tunnus = uuid4().hex
                PELIT[pelin_tunnus] = pelitila
                self._send_json(201, {
                    "id": pelin_tunnus,
                    "state": pelitila.tila(),
                })
                return

            osat = polku.strip("/").split("/")
            if len(osat) == 4 and osat[0] == "api" and osat[1] == "games" and osat[3] == "moves":
                pelitila = PELIT.get(osat[2])
                if pelitila is None:
                    self._send_json(404, {"error": "Peliä ei löydy."})
                    return

                tila = pelitila.pelaa_kierros(
                    data.get("player"),
                    data.get("opponent"),
                )
                self._send_json(200, {"state": tila})
                return

            self._send_json(404, {"error": "Päätepistettä ei löydy."})
        except PeliPaattynyt as virhe:
            self._send_json(409, {"error": str(virhe)})
        except (ValueError, json.JSONDecodeError) as virhe:
            self._send_json(400, {"error": str(virhe)})

    def _read_json(self):
        try:
            pituus = int(self.headers.get("Content-Length", "0"))
        except ValueError as virhe:
            raise ValueError("Virheellinen Content-Length.") from virhe
        if pituus <= 0 or pituus > 1_000_000:
            raise ValueError("Pyynnön sisältö puuttuu tai on liian suuri.")

        try:
            data = json.loads(self.rfile.read(pituus))
        except json.JSONDecodeError as virhe:
            raise ValueError("Pyynnön JSON on virheellinen.") from virhe
        if not isinstance(data, dict):
            raise ValueError("Pyynnön sisällön tulee olla JSON-olio.")
        return data

    def _send_json(self, status, data):
        sisalto = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(sisalto)))
        self.end_headers()
        self.wfile.write(sisalto)

    def log_message(self, format, *args):
        print(f"{self.address_string()} - {format % args}")


def main():
    palvelin = ThreadingHTTPServer(("127.0.0.1", 8000), Pelipalvelin)
    print("Peli käynnissä osoitteessa http://127.0.0.1:8000")
    try:
        palvelin.serve_forever()
    except KeyboardInterrupt:
        print("\nPalvelin suljetaan.")
    finally:
        palvelin.server_close()


if __name__ == "__main__":
    main()
