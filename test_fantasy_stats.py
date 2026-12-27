import unittest
from types import SimpleNamespace
from unittest.mock import Mock

import pandas as pd

from fantasy_stats import FantasyStats


class PlayerScoringTest(unittest.TestCase):
    def setUp(self):
        self.stats = FantasyStats.__new__(FantasyStats)
        self.stats.logger = Mock()
        self.stats.team_map = {}
        self.stats.finished_weeks = 2
        self.stats.player_ids = [1]
        self.stats.players_per_call = 10
        self.stats.draft_class = pd.DataFrame(
            columns=["playerId", "Team Name", "Round"]
        )
        self.stats.league = Mock(current_week=3)
        self.stats.league.settings.reg_season_count = 14
        self.player = SimpleNamespace(
            name="Player",
            playerId=1,
            proTeam="SEA",
            onTeamId=0,
            position="QB",
            total_points=15.5,
            projected_total_points=140,
            stats={0: {"points": 15.5}, 1: {"points": 10}, 2: {"points": 5.5}},
        )
        self.stats.league.player_info.return_value = [self.player]

    def test_top_players_show_last_week_after_total_points(self):
        self.stats.players = self.stats._get_all_player_scoring()
        html = self.stats.get_top_players("QB")
        self.assertLess(html.index("Total Points"), html.index("Last Week"))
        self.assertIn("<td>15.5</td>", html)
        self.assertIn("<td>5.5</td>", html)

    def test_week_one_does_not_show_the_season_total(self):
        self.stats.league.current_week = 1
        self.assertEqual(self.stats._get_all_player_scoring().at[0, "Last Week"], "-")

    def test_projected_points_are_not_actual_scores(self):
        self.player.stats[2] = {"projected_points": 8}
        scores = self.stats._get_all_player_scoring()
        self.assertEqual(scores.at[0, "Last Week"], "-")
        self.assertEqual(scores.at[0, "Total Points"], 10)

    def test_bye_week_is_distinct_from_zero_points(self):
        del self.player.stats[2]
        self.assertEqual(self.stats._get_all_player_scoring().at[0, "Last Week"], "-")
        self.player.stats[2] = {"points": 0}
        self.assertEqual(self.stats._get_all_player_scoring().at[0, "Last Week"], 0)
