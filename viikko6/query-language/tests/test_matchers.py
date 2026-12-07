import unittest
from unittest.mock import Mock
from statistics import Statistics

from matchers import All, And, HasAtLeast, HasFewerThan, Not, Or, PlaysIn
from player import Player


class TestMatchers(unittest.TestCase):
    def test_or_matches_goals_or_assists(self):
        players = [
            Player("Mitch Marner", "TOR", 27, 75),
            Player("Connor McDavid", "EDM", 26, 74),
            Player("William Nylander", "TOR", 45, 39),
            Player("Nathan MacKinnon", "COL", 32, 84),
            Player("Leon Draisaitl", "EDM", 52, 54),
            Player("Nikita Kucherov", "TBL", 37, 84),
            Player("Below thresholds", "TOR", 44, 69),
            Player("Assists threshold", "TOR", 0, 70),
        ]
        stats = Statistics(Mock(get_players=Mock(return_value=players)))
        matcher = Or(HasAtLeast(45, "goals"), HasAtLeast(70, "assists"))

        self.assertEqual(stats.matches(matcher), players[:6] + players[7:])

    def test_or_inside_and_matches_points_and_teams(self):
        players = [
            Player("David Pastrnak", "BOS", 43, 63),
            Player("Sam Reinhart", "FLA", 39, 42),
            Player("Nathan MacKinnon", "COL", 32, 84),
            Player("Cale Makar", "COL", 30, 62),
            Player("Aleksander Barkov", "FLA", 20, 51),
            Player("Below points", "BOS", 30, 39),
            Player("Other team", "TOR", 45, 39),
            Player("Points threshold", "COL", 30, 40),
        ]
        stats = Statistics(Mock(get_players=Mock(return_value=players)))
        matcher = And(
            HasAtLeast(70, "points"),
            Or(PlaysIn("COL"), PlaysIn("FLA"), PlaysIn("BOS"))
        )

        self.assertEqual(stats.matches(matcher), players[:5] + players[7:])

    def test_or_with_no_matchers_does_not_match(self):
        self.assertFalse(Or().test(Player("Player", "COL", 0, 0)))

    def test_or_stops_after_first_match(self):
        player = Player("Player", "COL", 0, 0)
        first = Mock()
        first.test.return_value = True
        second = Mock()

        self.assertTrue(Or(first, second).test(player))
        first.test.assert_called_once_with(player)
        second.test.assert_not_called()

    def test_nyr_players_with_fewer_than_two_goals(self):
        expected = [
            Player("Gabe Perreault", "NYR", 0, 0),
            Player("Zac Jones", "NYR", 1, 10),
            Player("Connor Mackey", "NYR", 0, 0),
            Player("Brennan Othmann", "NYR", 0, 2),
            Player("Chad Ruhwedel", "NYR", 0, 1),
            Player("Matthew Robertson", "NYR", 0, 0),
        ]
        players = expected + [
            Player("Two goals", "NYR", 2, 0),
            Player("Other team", "PHI", 1, 0),
        ]
        stats = Statistics(Mock(get_players=Mock(return_value=players)))

        matcher = And(
            Not(HasAtLeast(2, "goals")),
            PlaysIn("NYR")
        )

        self.assertEqual(stats.matches(matcher), expected)

    def test_all_matches_every_player(self):
        matcher = All()
        self.assertTrue(matcher.test(Player("First", "NYR", 0, 0)))
        self.assertTrue(matcher.test(Player("Second", "PHI", 2, 1)))

    def test_has_fewer_than_excludes_threshold_and_above(self):
        matcher = HasFewerThan(2, "goals")
        self.assertTrue(matcher.test(Player("Below", "NYR", 1, 0)))
        self.assertFalse(matcher.test(Player("Equal", "NYR", 2, 0)))
        self.assertFalse(matcher.test(Player("Above", "NYR", 3, 0)))


if __name__ == "__main__":
    unittest.main()
