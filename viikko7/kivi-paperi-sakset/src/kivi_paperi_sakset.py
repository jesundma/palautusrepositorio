from abc import ABC, abstractmethod

from tuomari import Tuomari


VOITTO_RAJA = 5


class KiviPaperiSakset(ABC):
    def pelaa(self):
        tuomari = Tuomari()
        self._aloita_peli()

        while (tuomari.ekan_pisteet < VOITTO_RAJA
               and tuomari.tokan_pisteet < VOITTO_RAJA):
            ekan_siirto = input("Ensimmäisen pelaajan siirto: ")
            tokan_siirto = self._toisen_siirto(ekan_siirto)

            if not (self._onko_ok_siirto(ekan_siirto)
                    and self._onko_ok_siirto(tokan_siirto)):
                break

            tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)
            print(tuomari)

        if tuomari.ekan_pisteet >= VOITTO_RAJA:
            print("Ensimmäinen pelaaja voitti pelin!")
        elif tuomari.tokan_pisteet >= VOITTO_RAJA:
            print("Toinen pelaaja voitti pelin!")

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
