from .base import BaseClient
class StrongestClient(BaseClient):
    def __init__(self):
        base_url = "https://compete-strongest-com.global.ssl.fastly.net/api/p"
        super().__init__(base_url)

    def fetch_metadata(self, comp_id: str):
        return self._request_json(f"/competitions/{comp_id}/")

    def fetch_divisions(self, comp_id: str):
        return self._request_json(f"/competitions/{comp_id}/divisions/")

    def fetch_workouts(self, comp_id: str):
            return self._request_json(f"/competitions/{comp_id}/workouts/")

    def fetch_leaderboard_page(self, div_id: str, page: int = 1):
        return self._request_json(
            f"/divisions/{div_id}/leaderboard/",
            params={'p': page}) 

    def fetch_profile(self, profile_id: int):
        return self._request_json(f"/athletes/{profile_id}")

    def fetch_scoring_policies(self, comp_id: str):
        return self._request_json(f"/competitions/{comp_id}/scoring-policies/")

    def fetch_event_configs(self, comp_id: str):
        return self._request_json(f"/competitions/{comp_id}/event-configs/")