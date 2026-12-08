import unittest

from komennot import Erotus, Kumoa, Nollaus, Summa
from sovelluslogiikka import Sovelluslogiikka


class TestKomennot(unittest.TestCase):
    def test_summa_ja_erotus_lukevat_ajantasaisen_syotteen(self):
        sovellus = Sovelluslogiikka(10)
        syote = ["3"]
        summa = Summa(sovellus, lambda: syote[0])
        erotus = Erotus(sovellus, lambda: syote[0])

        summa.suorita()
        self.assertEqual(sovellus.arvo(), 13)
        syote[0] = "5"
        erotus.suorita()
        self.assertEqual(sovellus.arvo(), 8)

    def test_virheellinen_syote_sailyttaa_arvon(self):
        for komento in (Summa, Erotus):
            with self.subTest(komento=komento):
                sovellus = Sovelluslogiikka(10)
                komento(sovellus, lambda: "ei luku").suorita()
                self.assertEqual(sovellus.arvo(), 10)

    def test_nollaus_ja_kumoa(self):
        sovellus = Sovelluslogiikka(10)
        nollaus = Nollaus(sovellus, lambda: "")
        nollaus.suorita()
        self.assertEqual(sovellus.arvo(), 0)
        nollaus.kumoa()
        self.assertEqual(sovellus.arvo(), 10)

    def test_suoritettuja_komentoja_voi_kumota_perakkaisesti(self):
        sovellus = Sovelluslogiikka()
        syote = ["1"]
        summa = Summa(sovellus, lambda: syote[0])
        historia = []
        kumoa = Kumoa(sovellus, lambda: "", historia)

        for maara in range(1, 6):
            syote[0] = str(maara)
            summa.suorita()
            historia.append(summa)

        for odotettu in (10, 6, 3, 1, 0):
            kumoa.suorita()
            self.assertEqual(sovellus.arvo(), odotettu)

    def test_kumoa_komentojen_sekvenssin(self):
        sovellus = Sovelluslogiikka()
        syote = ["10"]
        summa = Summa(sovellus, lambda: syote[0])
        erotus = Erotus(sovellus, lambda: syote[0])
        historia = []
        kumoa = Kumoa(sovellus, lambda: "", historia)

        for komento, arvo in ((summa, "10"), (erotus, "6"), (erotus, "2")):
            syote[0] = arvo
            komento.suorita()
            historia.append(komento)

        kumoa.suorita()
        self.assertEqual(sovellus.arvo(), 4)
        syote[0] = "4"
        summa.suorita()
        historia.append(summa)
        for odotettu in (4, 10, 0):
            kumoa.suorita()
            self.assertEqual(sovellus.arvo(), odotettu)
