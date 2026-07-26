from unittest.mock import patch

from bs4 import BeautifulSoup

from fflb.local_comp import LocalCompClient


EVENTS_HTML = """
<html><body>
  <span class="eventDetailLink" eventid="42">Spring Throwdown</span>
  <div id="eventDetailArea-42">
\t
Location
\t
March 1, 2024
\t
</div>
  <span class="eventDetailLink" eventid="43">Fall Classic</span>
  <div id="eventDetailArea-43">
Somewhere
April 2, 2024
</div>
</body></html>
"""

DIVISIONS_HTML = """
<html><body>
  <td id="eventDivisionDropdownCell">
    <select>
      <option value="1">RX\nMen</option>
      <option value="2">Scaled Women</option>
    </select>
  </td>
</body></html>
"""

LEADERBOARD_HTML = """
<html><body>
  <table>
    <tr>
      <td>1</td>
      <td>
        <div class="teamName" teamid="t1">team alpha</div>
        <div>CrossFit Box</div>
      </td>
      <td class="pointsCell">100</td>
      <td class="resultDetailCell"><div>10:00</div><div>5</div></td>
      <td class="resultDetailCell"><div>20</div></td>
    </tr>
    <tr>
      <td>2</td>
      <td>
        <div class="teamName" teamid="t2">team beta</div>
      </td>
      <td class="pointsCell">90</td>
      <td class="resultDetailCell"><div>11:00</div></td>
      <td class="resultDetailCell"><div>18</div></td>
    </tr>
  </table>
  <td class="resultDetailHeader" title="Workout A">W1</td>
  <td class="resultDetailHeader" title="Workout B">W2</td>
</body></html>
"""


class TestFetchCompetitions:
    def test_parses_event_spans(self):
        client = LocalCompClient()
        with patch.object(client, "_request_json", return_value=EVENTS_HTML) as req:
            events = client.fetch_competitions()

        req.assert_called_once_with("/controller/event/view-all")
        assert events == [
            {"id": "42", "name": "Spring Throwdown", "date": "March 1, 2024"},
            {"id": "43", "name": "Fall Classic", "date": "April 2, 2024"},
        ]


class TestFetchDivisions:
    def test_parses_dropdown_options(self):
        client = LocalCompClient()
        with patch.object(client, "_request_json", return_value=DIVISIONS_HTML) as req:
            divisions = client.fetch_divisions(42)

        req.assert_called_once_with(
            "/controller/event/leaderboard",
            params={"eventId": 42},
        )
        assert divisions == [
            {"division_id": "1", "division_name": "RX Men"},
            {"division_id": "2", "division_name": "Scaled Women"},
        ]


class TestLeaderboardParsers:
    def test_get_teams(self):
        soup = BeautifulSoup(LEADERBOARD_HTML, "html.parser")
        teams = LocalCompClient._get_teams(soup)
        assert teams == [
            {"name": "Team Alpha", "id": "t1", "rank": "1", "gym": "CrossFit Box"},
            {"name": "Team Beta", "id": "t2", "rank": "2", "gym": None},
        ]

    def test_get_workouts(self):
        soup = BeautifulSoup(LEADERBOARD_HTML, "html.parser")
        assert LocalCompClient._get_workouts(soup) == [
            {"name": "Workout A", "enum": "W1"},
            {"name": "Workout B", "enum": "W2"},
        ]

    def test_get_points(self):
        soup = BeautifulSoup(LEADERBOARD_HTML, "html.parser")
        assert LocalCompClient._get_points(soup) == ["100", "90"]

    def test_get_results(self):
        soup = BeautifulSoup(LEADERBOARD_HTML, "html.parser")
        assert LocalCompClient._get_results(soup) == [
            ["10:00", "5"],
            ["20"],
            ["11:00"],
            ["18"],
        ]


class TestFetchLeaderboardPage:
    def test_return_soup(self):
        client = LocalCompClient()
        with patch.object(client, "_request_json", return_value=LEADERBOARD_HTML):
            soup = client.fetch_leaderboard_page(42, 1, return_soup=True)
        assert isinstance(soup, BeautifulSoup)

    def test_assembles_entrants_workouts_and_scores(self):
        client = LocalCompClient()
        with patch.object(client, "_request_json", return_value=LEADERBOARD_HTML) as req:
            output = client.fetch_leaderboard_page(42, 7)

        req.assert_called_once_with(
            "/controller/event/ajax/leaderboard-detail",
            params={"eventDivisionId": 7, "eventId": 42},
        )
        assert output["comp_id"] == 42
        assert output["division_id"] == 7
        assert output["entrants"][0]["points"] == "100"
        assert output["entrants"][1]["points"] == "90"
        assert len(output["workouts"]) == 2
        assert output["scores"][0] == {
            "id": "t1",
            "enum": "W1",
            "results": ["10:00", "5"],
        }
        assert output["scores"][1]["enum"] == "W2"
        assert output["scores"][2]["id"] == "t2"
