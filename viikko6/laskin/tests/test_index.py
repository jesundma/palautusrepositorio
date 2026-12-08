import unittest
from unittest.mock import patch

import index


class TestMain(unittest.TestCase):
    @patch("index.Kayttoliittyma")
    @patch("index.Tk")
    def test_initializes_interface_before_mainloop(self, tk, interface):
        events = []
        interface.return_value.kaynnista.side_effect = lambda: events.append("interface")
        tk.return_value.mainloop.side_effect = lambda: events.append("mainloop")

        index.main()

        interface.assert_called_once()
        self.assertIs(interface.call_args.args[1], tk.return_value)
        self.assertEqual(events, ["interface", "mainloop"])


if __name__ == "__main__":
    unittest.main()
