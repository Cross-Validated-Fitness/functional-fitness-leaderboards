from .base import BaseClient
class ScoreItClient(BaseClient):
    def __init__(self):
        super().__init__(base_url="https://scoreit.co.za")

    def fetch_competitions(self):
        passed = self._request_json('/events/passedEvents')
        upcoming = self._request_json('/events/upcomingEvents')
        return passed + upcoming

    def fetch_metadata(self, comp_id: str):
        return self._request_json(f'/events/upcomingEvent/{comp_id}')

    def fetch_leaderboard_page(
        self,
        comp_id: str,
        div_id: str
    ):
        path = f'/EventTeamScoring/leaderboard/{comp_id}'
        params = {'divisionRef': div_id}
        return self._request_json(path, params=params)