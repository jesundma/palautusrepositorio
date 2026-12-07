class _Komento:  # pylint: disable=too-few-public-methods
    def __init__(self, sovelluslogiikka, lue_syote):
        self._sovelluslogiikka = sovelluslogiikka
        self._lue_syote = lue_syote
        self._arvot_ennen_suoritusta = []

    def kumoa(self):
        if self._arvot_ennen_suoritusta:
            self._sovelluslogiikka.aseta_arvo(self._arvot_ennen_suoritusta.pop())

    def _syote_lukuna(self):
        try:
            return int(self._lue_syote())
        except ValueError:
            return 0

    def _tallenna_arvo(self):
        self._arvot_ennen_suoritusta.append(self._sovelluslogiikka.arvo())


class Summa(_Komento):
    def suorita(self):
        self._tallenna_arvo()
        self._sovelluslogiikka.plus(self._syote_lukuna())


class Erotus(_Komento):
    def suorita(self):
        self._tallenna_arvo()
        self._sovelluslogiikka.miinus(self._syote_lukuna())


class Nollaus(_Komento):
    def suorita(self):
        self._tallenna_arvo()
        self._sovelluslogiikka.nollaa()


class Kumoa(_Komento):
    def __init__(self, sovelluslogiikka, lue_syote, komentohistoria):
        super().__init__(sovelluslogiikka, lue_syote)
        self._komentohistoria = komentohistoria

    def suorita(self):
        if self._komentohistoria:
            self._komentohistoria.pop().kumoa()
