from .base import BaseClient
class RogueFitnessClient(BaseClient):
    def __init__(self):
        super().__init__(
            base_url='https://www.roguefitness.com'
        )
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
            "Accept": "application/json, text/plain, */*",
            "Referer": "https://www.roguefitness.com/invitational/leaderboard",
            "Origin": "https://www.roguefitness.com",
        }
    
    def fetch_competitions(self):
        url = '/svc_event/events'
        return self._request_json(url, headers=self.headers)
    
    def fetch_metadata(self, comp_id: str):
        url = f'/svc_event/events/{comp_id}'
        return self._request_json(url, headers=self.headers)
    
    def fetch_leaderboard_page(self, comp_id: str, div_id: str, year: int | None = None, page: int = 1):
        if year is None:
            url = f'/svc_event/events/{comp_id}/divisions/{div_id}/leaderboard'
        else:
            url = f'/svc_event/events/{year}/{comp_id}/divisions/{div_id}/leaderboard'
        params = {
            'page': page,
            'sortEventNumber': 1,
            'sortType': 'over_rank',
            'sortOrder': 'asc'
        }
        return self._request_json(url, headers=self.headers, params=params)

class BTWBWireClient(BaseClient):
    def __init__(self):
        super().__init__(
            base_url = 'https://us-central1-btwb-thewire.cloudfunctions.net'
        )   
    def fetch_config(
        self,
        div_id: int,
        **kwargs
    ):
        path = '/ProdLeaderboards'
        params = {
            'division_id': div_id
        }
        return self._request_json(path,params=params)

    def fetch_leaderboard_page(
        self,
        leaderboard_id: int,
        page: int = 1,
        **kwargs
    ):
        path = f'/ProdLeaderboardPages'
        params = {
            'leaderboard_id': leaderboard_id,
            'page': page-1
        }
        return self._request_json(path,params=params)

class BTWBRogueClient(BaseClient):
    def __init__(self):
        super().__init__(
            base_url="https://rogue.btwb.com"
        )

    def fetch_leaderboard_page(
        self,
        comp_id: str,
        div_id: int,
        **kwargs
    ):
        path = f'/data/{comp_id}/standings-200-{div_id}.json'
        return self._request_json(path)