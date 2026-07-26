from unittest.mock import patch

import pytest
from requests.exceptions import HTTPError

from fflb.crossfit import (
    CompetitionNotFound,
    CrossFitClient,
    InvalidCompetition,
)


class TestGetPathType:
    @pytest.mark.parametrize(
        ("ctype", "expected"),
        [
            ("semifinal", "semifinals"),
            ("regional", "regionals"),
            ("sanctional", "sanctionals"),
            ("basic", "basicparent"),
            ("open", "open"),
            ("games", "games"),
        ],
    )
    def test_path_type_mapping(self, ctype, expected):
        assert CrossFitClient._get_path_type(ctype) == expected


class TestBuildLeaderboardUrl:
    def test_builds_expected_path(self):
        assert (
            CrossFitClient._build_leaderboard_url(2024, "open")
            == "/leaderboards/v2/competitions/open/2024/leaderboards"
        )


class TestBuildParams:
    def test_open_includes_page_scaled_and_division(self):
        params = CrossFitClient._build_params(
            comp_id=2, comp_type="open", div_id=1, scaled=1, page=3
        )
        assert params == {"page": 3, "scaled": 1, "division": 1}

    def test_games_includes_page_and_division(self):
        params = CrossFitClient._build_params(
            comp_id=10, comp_type="games", div_id=2, page=1
        )
        assert params == {"page": 1, "division": 2}

    def test_regional_uses_comp_id_key_and_skips_page(self):
        params = CrossFitClient._build_params(
            comp_id=5, comp_type="regional", div_id=1, page=9
        )
        assert params == {"regional": 5, "division": 1}

    def test_sanctional_uses_comp_id_key_and_skips_page(self):
        params = CrossFitClient._build_params(
            comp_id=39, comp_type="sanctional", div_id=None, page=1
        )
        assert params == {"sanctional": 39}

    def test_semifinal_includes_comp_id_key_and_page(self):
        params = CrossFitClient._build_params(
            comp_id=7, comp_type="semifinal", div_id=3, page=2
        )
        assert params == {"semifinal": 7, "page": 2, "division": 3}

    def test_omits_division_when_none(self):
        params = CrossFitClient._build_params(
            comp_id=2, comp_type="open", div_id=None
        )
        assert "division" not in params
        assert params["scaled"] == 0
        assert params["page"] == 1


class TestBuildCache:
    def test_leaf_competition_has_no_children(self, sample_competitions):
        cache = CrossFitClient._build_cache(sample_competitions)
        assert cache[2]["children"] == []
        assert cache[2]["parent"] == 1
        assert cache[2]["type"] == "open"
        assert cache[2]["year"] == 2024

    def test_all_slug_lists_same_type_year_siblings(self, sample_competitions):
        cache = CrossFitClient._build_cache(sample_competitions)
        assert cache[1]["slug"] == "all"
        assert cache[1]["children"] == [2]

    def test_parent_link_from_child(self, sample_competitions):
        # Parent after children so the all-slug overwrite is the final children list
        cache = CrossFitClient._build_cache(sample_competitions)
        assert cache[10]["children"] == []
        assert cache[10]["parent"] is None


class TestFetchCompetitions:
    def test_stores_cache_and_returns_payload(self, sample_competitions):
        client = CrossFitClient()
        with patch.object(client, "_request_json", return_value=sample_competitions) as req:
            result = client.fetch_competitions()

        req.assert_called_once_with("/competitions/v1/competitions")
        assert result == sample_competitions
        assert client._cache is not None
        assert 2 in client._cache


class TestFetchLeaderboardPage:
    def test_raises_when_competition_missing(self):
        client = CrossFitClient()
        client._cache = {}
        with pytest.raises(CompetitionNotFound, match="999"):
            client.fetch_leaderboard_page(999)

    def test_raises_for_parent_competition(self, sample_competitions):
        client = CrossFitClient()
        client._cache = CrossFitClient._build_cache(sample_competitions)
        with pytest.raises(InvalidCompetition, match="parent competition"):
            client.fetch_leaderboard_page(1)

    def test_fetches_open_leaderboard(self, sample_competitions):
        client = CrossFitClient()
        client._cache = CrossFitClient._build_cache(sample_competitions)
        payload = {"leaderboardRows": []}

        with patch.object(client, "_request_json", return_value=payload) as req:
            result = client.fetch_leaderboard_page(2, div_id=1, page=2)

        assert result == payload
        req.assert_called_once_with(
            "/leaderboards/v2/competitions/open/2024/leaderboards",
            params={"page": 2, "scaled": 0, "division": 1},
        )

    def test_loads_cache_when_empty(self, sample_competitions):
        client = CrossFitClient()
        payload = {"leaderboardRows": []}

        def fake_request(endpoint, params=None):
            if endpoint == "/competitions/v1/competitions":
                return sample_competitions
            return payload

        with patch.object(client, "_request_json", side_effect=fake_request):
            result = client.fetch_leaderboard_page(10)

        assert result == payload
        assert client._cache is not None

    def test_maps_known_unavailable_sanctional_http_error(self, sample_competitions):
        client = CrossFitClient()
        client._cache = CrossFitClient._build_cache(sample_competitions)
        error = HTTPError("404 Client Error: Not Found")

        with patch.object(client, "_request_json", side_effect=error):
            with pytest.raises(InvalidCompetition, match="not availalble"):
                client.fetch_leaderboard_page(39)

    def test_rethrows_other_http_errors(self, sample_competitions):
        client = CrossFitClient()
        client._cache = CrossFitClient._build_cache(sample_competitions)
        error = HTTPError("500 Server Error: Internal")

        with patch.object(client, "_request_json", side_effect=error):
            with pytest.raises(HTTPError, match="500"):
                client.fetch_leaderboard_page(10)
