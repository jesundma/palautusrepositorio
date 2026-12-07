# Command objects expose a single operation.
# pylint: disable=too-few-public-methods

class _Komento:
    def __init__(self, sovelluslogiikka, lue_syote):
        self._sovelluslogiikka = sovelluslogiikka
        self._lue_syote = lue_syote

    def _syote_lukuna(self):
        try:
            return int(self._lue_syote())
        except ValueError:
            return 0


class Summa(_Komento):
    def suorita(self):
        self._sovelluslogiikka.plus(self._syote_lukuna())


class Erotus(_Komento):
    def suorita(self):
        self._sovelluslogiikka.miinus(self._syote_lukuna())


class Nollaus(_Komento):
    def suorita(self):
        self._sovelluslogiikka.nollaa()


class Kumoa(_Komento):
    def suorita(self):
        # Kumoamista ei ole vielä toteutettu.
        pass
