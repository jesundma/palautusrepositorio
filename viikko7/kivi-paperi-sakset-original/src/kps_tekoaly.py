from kivi_paperi_sakset import KiviPaperiSakset
from tekoaly import Tekoaly


class KPSTekoaly(KiviPaperiSakset):
    def _aloita_peli(self):
        self._tekoaly = self._luo_tekoaly()
        self._ensimmainen_kierros = True

    def _luo_tekoaly(self):
        return Tekoaly()

    def _toisen_siirto(self, ensimmaisen_siirto):
        siirto = self._tekoaly.anna_siirto()
        print(f"Tietokone valitsi: {siirto}")

        # Alkuperäinen peli tallentaa siirrot vasta ensimmäisen kierroksen jälkeen.
        if not self._ensimmainen_kierros:
            self._tekoaly.aseta_siirto(ensimmaisen_siirto)
        self._ensimmainen_kierros = False

        return siirto
