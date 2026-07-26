from .base import BaseClient
class CompetitionCornerClient(BaseClient):
    def __init__(self, *args, **kwargs):
        super().__init__(base_url="https://scoreit.co.za")

    def fetch_competitions(self):
        passed = self._request_json('/events/passedEvents')
        upcoming = self._request_json('/events/upcomingEvents')
        return passed + upcoming

    def fetch_metadata(self, comp_id: str, **kwargs):
        return self._request_json(f'/events/upcomingEvent/{comp_id}')

    def fetch_leaderboard_page(
        self,
        comp_id: str,
        div_id: str,
        **kwargs
    ):
        path = f'/EventTeamScoring/leaderboard/{comp_id}'
        params = {'divisionRef': div_id}
        return self._request_json(path, params=params)