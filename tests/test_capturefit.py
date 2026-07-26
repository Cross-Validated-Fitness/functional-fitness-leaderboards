from unittest.mock import patch

from bs4 import BeautifulSoup

from fflb.capturefit import CaptureFitClient


PAST_EVENTS_HTML = """
<html><body>
  <div class="event" data-year="2024">
    <a class="title" href="/events/winter-throwdown">Winter Throwdown</a><br/><span>Jan 10-12</span>
  </div>
  <div class="event" data-year="2023">
    <a class="title" href="/events/summer-classic">Summer Classic</a><br/><span>Jul 4-5</span>
  </div>
</body></html>
"""

LEADERBOARD_HTML = """
<html><body>
  <script>var staticleaderboard = true; var id = 'comp-99';</script>
</body></html>
"""


class TestGetEventsTitlesAndDates:
    def test_parses_event_cards(self):
        soup = BeautifulSoup(PAST_EVENTS_HTML, "html.parser")
        events = CaptureFitClient.get_events_titles_and_dates(soup)

        assert events == [
            {
                "event_link": "/events/winter-throwdown",
                "title": "Winter Throwdown",
                "dates": "Jan 10-12",
                "year": 2024,
            },
            {
                "event_link": "/events/summer-classic",
                "title": "Summer Classic",
                "dates": "Jul 4-5",
                "year": 2023,
            },
        ]

    def test_empty_page(self):
        soup = BeautifulSoup("<html></html>", "html.parser")
        assert CaptureFitClient.get_events_titles_and_dates(soup) == []


class TestFetchCompIdFromSlug:
    def test_extracts_id_from_script(self):
        client = CaptureFitClient()
        with patch.object(client, "_request_json", return_value=LEADERBOARD_HTML) as req:
            comp_id = client.fetch_comp_id_from_slug("winter-throwdown")

        req.assert_called_once_with("/leaderboard/winter-throwdown")
        assert comp_id == "comp-99"

    def test_returns_none_when_script_missing(self):
        client = CaptureFitClient()
        with patch.object(client, "_request_json", return_value="<html></html>"):
            assert client.fetch_comp_id_from_slug("missing") is None


class TestFetchCompetitions:
    def test_return_soup_short_circuits(self):
        client = CaptureFitClient()
        with patch.object(client, "_request_json", return_value=PAST_EVENTS_HTML):
            soup = client.fetch_competitions(return_soup=True)

        assert isinstance(soup, BeautifulSoup)
        assert soup.find("div", class_="event") is not None

    def test_enriches_with_slug_and_comp_id(self):
        client = CaptureFitClient()
        with (
            patch.object(client, "_request_json", return_value=PAST_EVENTS_HTML),
            patch.object(
                client,
                "fetch_comp_id_from_slug",
                side_effect=["id-1", "id-2"],
            ) as fetch_id,
        ):
            result = client.fetch_competitions()

        assert fetch_id.call_args_list[0].args == ("winter-throwdown",)
        assert fetch_id.call_args_list[1].args == ("summer-classic",)
        assert result[0]["slug"] == "winter-throwdown"
        assert result[0]["comp_id"] == "id-1"
        assert result[1]["slug"] == "summer-classic"
        assert result[1]["comp_id"] == "id-2"


class TestFetchDivisionsAndLeaderboard:
    def test_fetch_divisions(self):
        client = CaptureFitClient()
        payload = [{"name": "RX"}]
        with patch.object(client, "_request_json", return_value=payload) as req:
            assert client.fetch_divisions("comp-1") == payload
        req.assert_called_once_with("/api/event-workouts/divisions/comp-1")

    def test_fetch_leaderboard_page_posts_payload(self):
        client = CaptureFitClient()
        payload = {"rows": []}
        with patch.object(client, "_request_json", return_value=payload) as req:
            result = client.fetch_leaderboard_page(
                "comp-1", entrytype="individual", category="rx", gender="f"
            )

        assert result == payload
        req.assert_called_once_with(
            "/api/leaderboards/get-calulated-leaderboard",
            method="POST",
            data={
                "event": "comp-1",
                "entrytype": "individual",
                "category": "rx",
                "gender": "f",
            },
        )
