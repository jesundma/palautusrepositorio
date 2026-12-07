import unittest
from unittest.mock import Mock
from statistics import Statistics

from player import Player
from query_builder import QueryBuilder


class TestQueryBuilder(unittest.TestCase):
    def setUp(self):
        self.players = [
            Player("Alexis Lafrenière", "NYR", 17, 28),
            Player("Jonny Brodzinski", "NYR", 12, 7),
            Player("Adam Fox", "NYR", 10, 51),
            Player("Below minimum", "NYR", 9, 0),
            Player("At maximum", "NYR", 20, 0),
            Player("Other team", "BOS", 15, 0),
        ]
        self.stats = Statistics(Mock(get_players=Mock(return_value=self.players)))

    def test_empty_query_matches_all_players(self):
        self.assertEqual(self.stats.matches(QueryBuilder().build()), self.players)

    def test_team_query(self):
        matcher = QueryBuilder().plays_in("NYR").build()

        self.assertEqual(self.stats.matches(matcher), self.players[:5])

    def test_chained_query_combines_all_conditions(self):
        query = QueryBuilder().plays_in("NYR")
        matcher = (
            query.has_at_least(10, "goals")
            .has_fewer_than(20, "goals")
            .build()
        )

        self.assertEqual(self.stats.matches(matcher), self.players[:3])

    def test_built_matcher_is_not_changed_by_later_conditions(self):
        query = QueryBuilder().plays_in("NYR")
        team_matcher = query.build()
        goals_matcher = query.has_at_least(10, "goals").build()

        self.assertEqual(self.stats.matches(team_matcher), self.players[:5])
        self.assertEqual(
            self.stats.matches(goals_matcher),
            self.players[:3] + [self.players[4]]
        )


if __name__ == "__main__":
    unittest.main()
