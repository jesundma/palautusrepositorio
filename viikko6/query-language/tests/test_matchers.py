import unittest
from unittest.mock import Mock
from statistics import Statistics

from matchers import All, And, HasAtLeast, HasFewerThan, Not, PlaysIn
from player import Player


class TestMatchers(unittest.TestCase):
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
