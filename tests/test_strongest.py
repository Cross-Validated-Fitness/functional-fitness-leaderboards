from unittest.mock import patch

from fflb.strongest import StrongestClient


class TestStrongestClient:
    def test_fetch_metadata(self):
        client = StrongestClient()
        with patch.object(client, "_request_json", return_value={"id": "c1"}) as req:
            assert client.fetch_metadata("c1") == {"id": "c1"}
        req.assert_called_once_with("/competitions/c1/")

    def test_fetch_divisions(self):
        client = StrongestClient()
        with patch.object(client, "_request_json", return_value=[]) as req:
            assert client.fetch_divisions("c1") == []
        req.assert_called_once_with("/competitions/c1/divisions/")

    def test_fetch_workouts(self):
        client = StrongestClient()
        with patch.object(client, "_request_json", return_value=[]) as req:
            assert client.fetch_workouts("c1") == []
        req.assert_called_once_with("/competitions/c1/workouts/")

    def test_fetch_leaderboard_page(self):
        client = StrongestClient()
        with patch.object(client, "_request_json", return_value={"rows": []}) as req:
            assert client.fetch_leaderboard_page("d1", page=3) == {"rows": []}
        req.assert_called_once_with("/divisions/d1/leaderboard/", params={"p": 3})

    def test_fetch_profile(self):
        client = StrongestClient()
        with patch.object(client, "_request_json", return_value={"name": "A"}) as req:
            assert client.fetch_profile(42) == {"name": "A"}
        req.assert_called_once_with("/athletes/42")

    def test_fetch_scoring_policies(self):
        client = StrongestClient()
        with patch.object(client, "_request_json", return_value={}) as req:
            assert client.fetch_scoring_policies("c1") == {}
        req.assert_called_once_with("/competitions/c1/scoring-policies/")

    def test_fetch_event_configs(self):
        client = StrongestClient()
        with patch.object(client, "_request_json", return_value={}) as req:
            assert client.fetch_event_configs("c1") == {}
        req.assert_called_once_with("/competitions/c1/event-configs/")
