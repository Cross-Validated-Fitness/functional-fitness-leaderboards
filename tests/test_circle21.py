from unittest.mock import patch

from fflb.circle21 import Circle21Client


class TestPaginate:
    def test_stops_when_next_page_is_none(self):
        client = Circle21Client()
        seen_pages = []
        pages = [
            {"data": [{"id": 1}, {"id": 2}], "next_page_url": "https://x/page/2"},
            {"data": [{"id": 3}], "next_page_url": None},
        ]

        def fake_request(path, params):
            # _paginate mutates the same params dict; snapshot page as called
            seen_pages.append(params["page"])
            return pages[params["page"] - 1]

        with patch.object(client, "_request_json", side_effect=fake_request) as req:
            result = client._paginate("/competition", per_page=2)

        assert result == [{"id": 1}, {"id": 2}, {"id": 3}]
        assert seen_pages == [1, 2]
        assert req.call_count == 2
        assert req.call_args_list[0].args[0] == "/competition"

    def test_single_page(self):
        client = Circle21Client()
        with patch.object(
            client,
            "_request_json",
            return_value={"data": [{"id": 1}], "next_page_url": None},
        ):
            assert client._paginate("/competition") == [{"id": 1}]


class TestCircle21Fetches:
    def test_fetch_competitions_uses_paginate(self):
        client = Circle21Client()
        with patch.object(client, "_paginate", return_value=[{"id": 1}]) as paginate:
            assert client.fetch_competitions(per_page=50) == [{"id": 1}]
        paginate.assert_called_once_with("/competition", per_page=50)

    def test_fetch_metadata_by_slug(self):
        client = Circle21Client()
        with patch.object(client, "_request_json", return_value={"slug": "foo"}) as req:
            assert client.fetch_metadata_by_slug("foo") == {"slug": "foo"}
        req.assert_called_once_with("/competition/slug/foo")

    def test_fetch_metadata(self):
        client = Circle21Client()
        with patch.object(client, "_request_json", return_value={"id": "9"}) as req:
            assert client.fetch_metadata("9") == {"id": "9"}
        req.assert_called_once_with("/competition/9")

    def test_fetch_workouts(self):
        client = Circle21Client()
        with patch.object(client, "_paginate", return_value=[{"wod": 1}]) as paginate:
            assert client.fetch_workouts("9", per_page=25) == [{"wod": 1}]
        paginate.assert_called_once_with(
            "/wods", params={"competition_id": "9"}, per_page=25
        )

    def test_fetch_leaderboard_page(self):
        client = Circle21Client()
        with patch.object(client, "_request_json", return_value={"rows": []}) as req:
            assert client.fetch_leaderboard_page("9", "d1", page=2) == {"rows": []}
        req.assert_called_once_with(
            "/leaderboard",
            params={"competition_id": "9", "division_id": "d1"},
        )
