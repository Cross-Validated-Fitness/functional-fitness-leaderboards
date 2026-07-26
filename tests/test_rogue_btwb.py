from unittest.mock import patch

from fflb.rogue_btwb import BTWBRogueClient, BTWBWireClient, RogueFitnessClient


class TestRogueFitnessClient:
    def test_fetch_competitions_sends_headers(self):
        client = RogueFitnessClient()
        with patch.object(client, "_request_json", return_value=[]) as req:
            assert client.fetch_competitions() == []
        req.assert_called_once_with("/svc_event/events", headers=client.headers)

    def test_fetch_metadata(self):
        client = RogueFitnessClient()
        with patch.object(client, "_request_json", return_value={"id": "e1"}) as req:
            assert client.fetch_metadata("e1") == {"id": "e1"}
        req.assert_called_once_with("/svc_event/events/e1", headers=client.headers)

    def test_fetch_leaderboard_page_without_year(self):
        client = RogueFitnessClient()
        with patch.object(client, "_request_json", return_value={}) as req:
            client.fetch_leaderboard_page("e1", "d1", page=2)
        req.assert_called_once_with(
            "/svc_event/events/e1/divisions/d1/leaderboard",
            headers=client.headers,
            params={
                "page": 2,
                "sortEventNumber": 1,
                "sortType": "over_rank",
                "sortOrder": "asc",
            },
        )

    def test_fetch_leaderboard_page_with_year(self):
        client = RogueFitnessClient()
        with patch.object(client, "_request_json", return_value={}) as req:
            client.fetch_leaderboard_page("e1", "d1", year=2024, page=1)
        req.assert_called_once_with(
            "/svc_event/events/2024/e1/divisions/d1/leaderboard",
            headers=client.headers,
            params={
                "page": 1,
                "sortEventNumber": 1,
                "sortType": "over_rank",
                "sortOrder": "asc",
            },
        )


class TestBTWBWireClient:
    def test_fetch_config(self):
        client = BTWBWireClient()
        with patch.object(client, "_request_json", return_value={"ok": True}) as req:
            assert client.fetch_config(3) == {"ok": True}
        req.assert_called_once_with("/ProdLeaderboards", params={"division_id": 3})

    def test_fetch_leaderboard_page_zero_indexes_page(self):
        client = BTWBWireClient()
        with patch.object(client, "_request_json", return_value=[]) as req:
            client.fetch_leaderboard_page(99, page=2)
        req.assert_called_once_with(
            "/ProdLeaderboardPages",
            params={"leaderboard_id": 99, "page": 1},
        )


class TestBTWBRogueClient:
    def test_fetch_leaderboard_page(self):
        client = BTWBRogueClient()
        with patch.object(client, "_request_json", return_value={"rows": []}) as req:
            assert client.fetch_leaderboard_page("comp", 5) == {"rows": []}
        req.assert_called_once_with("/data/comp/standings-200-5.json")
