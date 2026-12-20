import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from web import PeliPaattynyt, Pelitila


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

    def test_peli_paattyy_kolmeen_voittoon_kahden_erolla(self):
        for siirrot, voittaja in ((("p", "k"), "player"), (("s", "k"), "opponent")):
            with self.subTest(voittaja=voittaja):
                peli = Pelitila("pvp")
                for _ in range(2):
                    tila = peli.pelaa_kierros(*siirrot)
                    self.assertFalse(tila["finished"])
                    self.assertIsNone(tila["winner"])
                tila = peli.pelaa_kierros(*siirrot)

                self.assertTrue(tila["finished"])
                self.assertEqual(tila["winner"], voittaja)
                self.assertEqual(tila["rounds"], 3)
                with self.assertRaises(PeliPaattynyt):
                    peli.pelaa_kierros(*siirrot)
                self.assertEqual(peli.tila(), tila)

    def test_tasapeli_ei_kerry_voittorajaa(self):
        peli = Pelitila("pvp")
        for _ in range(2):
            tila = peli.pelaa_kierros("p", "k")
        tila = peli.pelaa_kierros("k", "k")

        self.assertFalse(tila["finished"])
        self.assertEqual(tila["score"], {"player": 2, "opponent": 0, "ties": 1})

    def test_yhden_voiton_erosta_peli_jatkuu_kahden_erotukseen(self):
        for voittosiirto, haviosiirto, voittaja in (
            (("p", "k"), ("k", "p"), "player"),
            (("k", "p"), ("p", "k"), "opponent"),
        ):
            with self.subTest(voittaja=voittaja):
                peli = Pelitila("pvp")
                for siirto in (voittosiirto, haviosiirto) * 2 + (voittosiirto,):
                    tila = peli.pelaa_kierros(*siirto)
                    self.assertFalse(tila["finished"])
                    self.assertIsNone(tila["winner"])

                tila = peli.pelaa_kierros(*voittosiirto)
                self.assertTrue(tila["finished"])
                self.assertEqual(tila["winner"], voittaja)
                self.assertEqual(tila["score"][voittaja], 4)

    def test_kymmenen_tasapelia_ratkaisee_voittajan(self):
        for siirrot, pisteet, voittaja in (
            ([("p", "k")], (1, 0), "player"),
            ([("k", "p")], (0, 1), "opponent"),
            ([], (0, 0), "draw"),
            ([("p", "k"), ("k", "p")], (1, 1), "draw"),
        ):
            with self.subTest(pisteet=pisteet):
                peli = Pelitila("pvp")
                for siirto in siirrot:
                    self.assertFalse(peli.pelaa_kierros(*siirto)["finished"])
                for _ in range(9):
                    tila = peli.pelaa_kierros("k", "k")
                    self.assertFalse(tila["finished"])
                    self.assertIsNone(tila["winner"])

                tila = peli.pelaa_kierros("k", "k")
                self.assertTrue(tila["finished"])
                self.assertEqual(tila["winner"], voittaja)
                self.assertEqual(tila["score"], {
                    "player": pisteet[0], "opponent": pisteet[1], "ties": 10
                })
                with self.assertRaises(PeliPaattynyt):
                    peli.pelaa_kierros("k", "k")
                self.assertEqual(peli.tila(), tila)

    def test_virheellinen_siirto_ei_muuta_pelitilannetta(self):
        peli = Pelitila("smart")

        with self.assertRaises(ValueError):
            peli.pelaa_kierros("x")

        self.assertEqual(peli.tila()["rounds"], 0)
        self.assertEqual(peli.tila()["score"], {"player": 0, "opponent": 0, "ties": 0})


if __name__ == "__main__":
    unittest.main()
