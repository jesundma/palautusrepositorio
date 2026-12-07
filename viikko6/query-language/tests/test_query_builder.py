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

    def test_one_of_combines_independent_queries(self):
        players = [
            Player("Egor Zamula", "PHI", 3, 12),
            Player("Connor McDavid", "EDM", 26, 74),
            Player("Evan Bouchard", "EDM", 14, 53),
            Player("Rasmus Ristolainen", "PHI", 4, 15),
            Player("Nick Seeler", "PHI", 3, 17),
            Player("Leon Draisaitl", "EDM", 52, 54),
            Player("Cam York", "PHI", 4, 13),
            Player("Jamie Drysdale", "PHI", 7, 13),
            Player("Travis Sanheim", "PHI", 8, 22),
            Player("Too many goals", "PHI", 10, 10),
            Player("Too few assists", "PHI", 9, 9),
            Player("Too few points", "EDM", 20, 29),
            Player("Other team", "NYR", 3, 12),
        ]
        stats = Statistics(Mock(get_players=Mock(return_value=players)))
        query = QueryBuilder()
        matcher = query.one_of(
            query.plays_in("PHI").has_at_least(10, "assists").has_fewer_than(10, "goals"),
            query.plays_in("EDM").has_at_least(50, "points")
        ).build()

        self.assertEqual(stats.matches(matcher), players[:9])
        self.assertEqual(stats.matches(query.build()), players)

    def test_one_of_can_be_combined_and_nested(self):
        query = QueryBuilder()
        matcher = (
            query.has_at_least(10, "goals")
            .one_of(
                query.plays_in("NYR"),
                query.one_of(query.plays_in("BOS"), query.plays_in("PHI"))
            )
            .has_fewer_than(20, "goals")
            .build()
        )

        self.assertEqual(self.stats.matches(matcher), self.players[:3] + [self.players[5]])

    def test_one_of_without_alternatives_matches_nothing(self):
        self.assertEqual(self.stats.matches(QueryBuilder().one_of().build()), [])

    def test_not_adds_negated_condition_without_changing_original(self):
        query = QueryBuilder().plays_in("NYR")
        matcher = query.not_(QueryBuilder().has_at_least(20, "goals")).build()

        self.assertEqual(self.stats.matches(matcher), self.players[:4])
        self.assertEqual(self.stats.matches(query.build()), self.players[:5])


if __name__ == "__main__":
    unittest.main()
