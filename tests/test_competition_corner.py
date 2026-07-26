from unittest.mock import call, patch

from fflb.competition_corner import CompetitionCornerClient


class TestCompetitionCornerClient:
    def test_fetch_competitions_merges_passed_and_upcoming(self):
        client = CompetitionCornerClient()
        with patch.object(
            client,
            "_request_json",
            side_effect=[[{"id": "p1"}], [{"id": "u1"}]],
        ) as req:
            result = client.fetch_competitions()

        assert result == [{"id": "p1"}, {"id": "u1"}]
        assert req.call_args_list == [
            call("/events/passedEvents"),
            call("/events/upcomingEvents"),
        ]

    def test_fetch_metadata(self):
        client = CompetitionCornerClient()
        with patch.object(client, "_request_json", return_value={"id": "5"}) as req:
            assert client.fetch_metadata("5") == {"id": "5"}
        req.assert_called_once_with("/events/upcomingEvent/5")

    def test_fetch_leaderboard_page(self):
        client = CompetitionCornerClient()
        with patch.object(client, "_request_json", return_value={"board": []}) as req:
            assert client.fetch_leaderboard_page("5", "rx") == {"board": []}
        req.assert_called_once_with(
            "/EventTeamScoring/leaderboard/5",
            params={"divisionRef": "rx"},
        )
