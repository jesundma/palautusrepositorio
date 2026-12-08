import unittest
from unittest.mock import MagicMock, Mock, patch

from kayttoliittyma import Kayttoliittyma
from sovelluslogiikka import Sovelluslogiikka


class TestKayttoliittyma(unittest.TestCase):
    @patch("kayttoliittyma.StringVar")
    @patch("kayttoliittyma.ttk.Label")
    @patch("kayttoliittyma.ttk.Button")
    @patch("kayttoliittyma.ttk.Entry")
    def test_komennot_paivittavat_kayttoliittyman(
        self, entry, button, _label, arvo_var
    ):
        sovellus = Sovelluslogiikka()
        kayttoliittyma = Kayttoliittyma(sovellus, Mock())
        entry.return_value.get.return_value = "7"
        painikkeet = {}

        def luo_painike(**kwargs):
            painikkeet[kwargs["text"]] = (MagicMock(), kwargs["command"])
            return painikkeet[kwargs["text"]][0]

        button.side_effect = luo_painike
        kayttoliittyma.kaynnista()
        painikkeet["Summa"][1]()
        self.assertEqual(sovellus.arvo(), 7)
        painikkeet["Nollaus"][0].__setitem__.assert_called_with("state", "normal")
        arvo_var.return_value.set.assert_called_with(7)
        entry.return_value.delete.assert_called_once()

        painikkeet["Kumoa"][1]()
        self.assertEqual(sovellus.arvo(), 0)
        painikkeet["Kumoa"][0].__setitem__.assert_called_with("state", "disabled")

        painikkeet["Nollaus"][1]()
        self.assertEqual(sovellus.arvo(), 0)
        painikkeet["Nollaus"][0].__setitem__.assert_called_with("state", "disabled")

    @patch("kayttoliittyma.StringVar")
    @patch("kayttoliittyma.ttk.Label")
    @patch("kayttoliittyma.ttk.Button")
    @patch("kayttoliittyma.ttk.Entry")
    def test_laskutoimitukset_ja_useat_kumoamiset(
        self, entry, button, _label, _arvo_var
    ):
        sovellus = Sovelluslogiikka()
        kayttoliittyma = Kayttoliittyma(sovellus, Mock())
        painikkeet = {}

        def luo_painike(**kwargs):
            painikkeet[kwargs["text"]] = (MagicMock(), kwargs["command"])
            return painikkeet[kwargs["text"]][0]

        button.side_effect = luo_painike
        kayttoliittyma.kaynnista()

        for nimi, syote, odotettu in (
            ("Summa", "10", 10),
            ("Erotus", "6", 4),
            ("Erotus", "2", 2),
            ("Kumoa", "", 4),
            ("Summa", "4", 8),
            ("Kumoa", "", 4),
            ("Kumoa", "", 10),
            ("Kumoa", "", 0),
        ):
            entry.return_value.get.return_value = syote
            painikkeet[nimi][1]()
            self.assertEqual(sovellus.arvo(), odotettu)

        entry.return_value.get.return_value = "virheellinen"
        painikkeet["Summa"][1]()
        self.assertEqual(sovellus.arvo(), 0)
