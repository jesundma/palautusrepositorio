import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from web import Pelitila


class WebPelienTestit(unittest.TestCase):
    def test_perustekoaly_kayttaa_olemassa_olevaa_tekoalya_ja_tuomaria(self):
        peli = Pelitila("easy")

        tila = peli.pelaa_kierros("k")

        self.assertEqual(tila["score"], {"player": 0, "opponent": 1, "ties": 0})
        self.assertEqual(tila["history"][0], {
            "player": "k",
            "opponent": "p",
            "result": "loss",
        })

    def test_kaksinpeli_kirjaa_tasapelin(self):
        peli = Pelitila("pvp")

        tila = peli.pelaa_kierros("s", "s")

        self.assertEqual(tila["score"], {"player": 0, "opponent": 0, "ties": 1})
        self.assertEqual(tila["history"][0]["result"], "tie")

    def test_virheellinen_siirto_ei_muuta_pelitilannetta(self):
        peli = Pelitila("smart")

        with self.assertRaises(ValueError):
            peli.pelaa_kierros("x")

        self.assertEqual(peli.tila()["rounds"], 0)
        self.assertEqual(peli.tila()["score"], {"player": 0, "opponent": 0, "ties": 0})


if __name__ == "__main__":
    unittest.main()
