import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from index import main
from kps_parempi_tekoaly import KPSParempiTekoaly
from kps_pelaaja_vs_pelaaja import KPSPelaajaVsPelaaja
from kps_tekoaly import KPSTekoaly
from pelitehdas import luo_peli


def pelaa_syotteilla(peli, siirrot):
    tuloste = io.StringIO()
    with patch("builtins.input", side_effect=siirrot), redirect_stdout(tuloste):
        peli.pelaa()
    return tuloste.getvalue()


class Pelitesti(unittest.TestCase):
    def test_tehdas_tunnistaa_valinnan_lopun(self):
        for valinta, pelityyppi in (
            ("a", KPSPelaajaVsPelaaja),
            ("valinta b", KPSTekoaly),
            ("c", KPSParempiTekoaly),
        ):
            with self.subTest(valinta=valinta):
                self.assertIsInstance(luo_peli(valinta), pelityyppi)
        self.assertIsNone(luo_peli(""))
        self.assertIsNone(luo_peli("d"))

    def test_kaksinpeli_kysyy_molemmat_siirrot_ennen_lopetusta(self):
        tuloste = pelaa_syotteilla(KPSPelaajaVsPelaaja(), ["k", "s", "x", "p"])
        self.assertEqual(
            tuloste,
            "Pelitilanne: 1 - 0\nTasapelit: 0\n"
            "Kiitos!\nPelitilanne: 1 - 0\nTasapelit: 0\n",
        )
        tuloste = pelaa_syotteilla(KPSPelaajaVsPelaaja(), ["k", "x"])
        self.assertEqual(tuloste, "Kiitos!\nPelitilanne: 0 - 0\nTasapelit: 0\n")

    def test_peli_paattyy_kolmeen_voittoon_kahden_erolla(self):
        for siirrot, tilanne, voittaja in (
            (["p", "k"] * 3, "Pelitilanne: 3 - 0", "Ensimmäinen pelaaja"),
            (["s", "k"] * 3, "Pelitilanne: 0 - 3", "Toinen pelaaja"),
        ):
            with self.subTest(voittaja=voittaja):
                tuloste = pelaa_syotteilla(KPSPelaajaVsPelaaja(), siirrot)
                self.assertIn(tilanne, tuloste)
                self.assertIn(f"{voittaja} voitti pelin!", tuloste)

    def test_tasapelit_eivat_kerry_voittorajaa(self):
        siirrot = ["p", "k"] * 2 + ["k", "k"] * 3 + ["p", "k"]

        tuloste = pelaa_syotteilla(KPSPelaajaVsPelaaja(), siirrot)

        self.assertIn("Pelitilanne: 3 - 0\nTasapelit: 3", tuloste)
        self.assertIn("Ensimmäinen pelaaja voitti pelin!", tuloste)

    def test_yhden_voiton_erosta_peli_jatkuu_kahden_erotukseen(self):
        siirrot = ["p", "k", "k", "p"] * 2 + ["p", "k"] * 2

        tuloste = pelaa_syotteilla(KPSPelaajaVsPelaaja(), siirrot)

        self.assertIn("Pelitilanne: 3 - 2", tuloste)
        self.assertTrue(tuloste.endswith(
            "Ensimmäinen pelaaja voitti pelin!\n"
            "Kiitos!\nPelitilanne: 4 - 2\nTasapelit: 0\n"
        ))

    def test_kymmenen_tasapelia_ratkaisee_voittajan(self):
        for siirrot, tilanne, tulos in (
            (["p", "k"], "1 - 0", "Ensimmäinen pelaaja voitti pelin!"),
            (["k", "p"], "0 - 1", "Toinen pelaaja voitti pelin!"),
            ([], "0 - 0", "Molemmat pelaajat hävisivät pelin!"),
            (["p", "k", "k", "p"], "1 - 1", "Molemmat pelaajat hävisivät pelin!"),
        ):
            with self.subTest(tilanne=tilanne):
                tuloste = pelaa_syotteilla(
                    KPSPelaajaVsPelaaja(), siirrot + ["k", "k"] * 10
                )
                self.assertIn(f"Pelitilanne: {tilanne}\nTasapelit: 9\n", tuloste)
                self.assertTrue(tuloste.endswith(
                    f"{tulos}\nKiitos!\nPelitilanne: {tilanne}\nTasapelit: 10\n"
                ))

    def test_helppo_tekoaly_aloittaa_alusta_jokaisessa_pelissa(self):
        peli = KPSTekoaly()
        odotettu = (
            "Tietokone valitsi: p\nPelitilanne: 0 - 1\nTasapelit: 0\n"
            "Tietokone valitsi: s\nKiitos!\n"
            "Pelitilanne: 0 - 1\nTasapelit: 0\n"
        )
        for _ in range(2):
            self.assertEqual(pelaa_syotteilla(peli, ["k", "x"]), odotettu)

    def test_parannettu_tekoaly_sailyttaa_alkuperaisen_siirtojarjestyksen(self):
        peli = KPSParempiTekoaly()
        siirrot = ["k", "k", "p", "k", "p", "k", "p", "k", "x"]
        for _ in range(2):
            tuloste = pelaa_syotteilla(peli, siirrot)
            tietokoneen_siirrot = [
                rivi for rivi in tuloste.splitlines()
                if rivi.startswith("Tietokone valitsi:")
            ]
            self.assertEqual(
                tietokoneen_siirrot,
                [f"Tietokone valitsi: {siirto}" for siirto in
                 ("k", "k", "k", "k", "s", "p", "s")],
            )
            self.assertTrue(tuloste.endswith(
                "Toinen pelaaja voitti pelin!\n"
                "Kiitos!\nPelitilanne: 1 - 3\nTasapelit: 3\n"
            ))

    def test_paavalikko_pelaa_ja_lopettaa(self):
        tuloste = io.StringIO()
        with patch("builtins.input", side_effect=["a", "k", "s", "x", "p", "q"]):
            with redirect_stdout(tuloste):
                main()
        self.assertEqual(tuloste.getvalue().count("Valitse pelataanko"), 2)
        self.assertIn("Kiitos!\nPelitilanne: 1 - 0\nTasapelit: 0\n", tuloste.getvalue())


if __name__ == "__main__":
    unittest.main()
