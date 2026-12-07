import unittest
from unittest.mock import Mock
from statistics import Statistics

from player import Player
from query_parser import parse


class TestQueryParser(unittest.TestCase):
    def setUp(self):
        self.player = Player("Player", "NYR", 10, 7)

    def test_team_condition(self):
        self.assertTrue(parse(" team = NYR ").test(self.player))
        self.assertFalse(parse("team=EDM").test(self.player))

    def test_numeric_conditions_and_boundaries(self):
        for field, value in (("goals", 10), ("assists", 7), ("points", 17)):
            with self.subTest(field=field):
                self.assertTrue(parse(f"{field}>={value}").test(self.player))
                self.assertFalse(parse(f"{field}>={value + 1}").test(self.player))
                self.assertFalse(parse(f"{field}<{value}").test(self.player))
                self.assertTrue(parse(f"{field}<{value + 1}").test(self.player))

    def test_signed_integer_and_whitespace(self):
        self.assertTrue(parse("\tgoals\n>= -1  ").test(self.player))

    def test_not_negates_team_and_numeric_conditions(self):
        self.assertFalse(parse("not team = NYR").test(self.player))
        self.assertTrue(parse("not team = EDM").test(self.player))
        self.assertFalse(parse("not goals >= 10").test(self.player))
        self.assertTrue(parse("not goals < 10").test(self.player))

    def test_and_matches_example_and_thresholds(self):
        players = [Player(*row) for row in [
            ("Alexis Lafrenière", "NYR", 17, 28),
            ("Jonny Brodzinski", "NYR", 12, 7),
            ("Adam Fox", "NYR", 10, 51),
            ("Below minimum", "NYR", 9, 0),
            ("At maximum", "NYR", 20, 0),
            ("Other team", "BOS", 15, 0),
        ]]
        stats = Statistics(Mock(get_players=Mock(return_value=players)))

        matcher = parse("team = NYR and goals >= 10 and goals < 20")
        self.assertEqual(stats.matches(matcher), players[:3])

    def test_not_binds_only_to_following_condition(self):
        matcher = parse("not team = NYR and goals >= 10")
        self.assertFalse(matcher.test(self.player))
        self.assertTrue(matcher.test(Player("Other team", "EDM", 10, 0)))
        self.assertFalse(matcher.test(Player("Low goals", "EDM", 9, 0)))

    def test_or_matches_example(self):
        players = [
            Player(*row) for row in [
                ("Egor Zamula", "PHI", 3, 12),
                ("Connor McDavid", "EDM", 26, 74),
                ("Evan Bouchard", "EDM", 14, 53),
                ("Rasmus Ristolainen", "PHI", 4, 15),
                ("Nick Seeler", "PHI", 3, 17),
                ("Leon Draisaitl", "EDM", 52, 54),
                ("Cam York", "PHI", 4, 13),
                ("Jamie Drysdale", "PHI", 7, 13),
                ("Travis Sanheim", "PHI", 8, 22),
                ("Too many goals", "PHI", 10, 10),
                ("Too few assists", "PHI", 9, 9),
                ("Too few points", "EDM", 20, 29),
                ("Other team", "NYR", 3, 12),
            ]
        ]
        stats = Statistics(Mock(get_players=Mock(return_value=players)))
        matcher = parse(
            "team = PHI and assists >= 10 and goals < 10 "
            "or team = EDM and points >= 50"
        )

        self.assertEqual(stats.matches(matcher), players[:9])

    def test_not_and_or_precedence(self):
        matcher = parse("not team = NYR and goals >= 10 or team = FLA")
        self.assertFalse(matcher.test(self.player))
        self.assertTrue(matcher.test(Player("Edmonton", "EDM", 10, 0)))
        self.assertFalse(matcher.test(Player("Low goals", "EDM", 9, 0)))
        self.assertTrue(matcher.test(Player("Florida", "FLA", 0, 0)))

    def test_multiple_or_alternatives(self):
        matcher = parse("team = NYR or team = EDM or team = FLA")
        self.assertTrue(matcher.test(self.player))
        self.assertTrue(matcher.test(Player("Florida", "FLA", 0, 0)))
        self.assertFalse(matcher.test(Player("Boston", "BOS", 0, 0)))

    def test_invalid_queries_raise_value_error(self):
        queries = [
            "", "  ", "not", "team =", "team = and", "unknown >= 10",
            "team >= 10", "goals = 10", "goals > 10", "goals >= ten",
            "goals >= 1.5", "goals >= 10and team = NYR", "team = NYR !",
            "team = NYR team = EDM", "team = NYR and", "team = NYR or",
            "team = NYR and or team = EDM", "(team = NYR)", "not not team = NYR",
        ]
        for query in queries:
            with self.subTest(query=query):
                with self.assertRaises(ValueError) as error:
                    parse(query)
                self.assertTrue(str(error.exception))


if __name__ == "__main__":
    unittest.main()
