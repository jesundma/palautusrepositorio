from abc import ABC, abstractmethod

from tuomari import Tuomari


VOITTO_RAJA_MINIMI = 3
VOITTO_ERO_VAHINTAAN = 2
TASAPELI_RAJA = 10


def pelin_tulos(tuomari):
    eka = tuomari.ekan_pisteet
    toka = tuomari.tokan_pisteet
    if tuomari.tasapelit >= TASAPELI_RAJA:
        if eka > toka:
            return "player"
        if toka > eka:
            return "opponent"
        return "draw"
    if eka >= VOITTO_RAJA_MINIMI and eka - toka >= VOITTO_ERO_VAHINTAAN:
        return "player"
    if toka >= VOITTO_RAJA_MINIMI and toka - eka >= VOITTO_ERO_VAHINTAAN:
        return "opponent"
    return None


class KiviPaperiSakset(ABC):
    def pelaa(self):
        tuomari = Tuomari()
        self._aloita_peli()

        while pelin_tulos(tuomari) is None:
            ekan_siirto = input("Ensimmäisen pelaajan siirto: ")
            tokan_siirto = self._toisen_siirto(ekan_siirto)
            if not (self._onko_ok_siirto(ekan_siirto)
                    and self._onko_ok_siirto(tokan_siirto)):
                break

            tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)
            print(tuomari)

        tulos = pelin_tulos(tuomari)
        if tulos == "player":
            print("Ensimmäinen pelaaja voitti pelin!")
        elif tulos == "opponent":
            print("Toinen pelaaja voitti pelin!")
        elif tulos == "draw":
            print("Molemmat pelaajat hävisivät pelin!")

        print("Kiitos!")
        print(tuomari)

    def _aloita_peli(self):
        pass

    @abstractmethod
    def _toisen_siirto(self, ensimmaisen_siirto):
        pass

    @staticmethod
    def _onko_ok_siirto(siirto):
        return siirto in ("k", "p", "s")
