from .base import BaseClient
from requests.exceptions import HTTPError

class CompetitionNotFound(Exception):
    pass

class InvalidCompetition(Exception):
    pass

class CrossFitClient(BaseClient):
    def __init__(self):
        super().__init__(base_url="https://c3po.crossfit.com/api")
        self._cache = None

    @staticmethod
    def _build_cache(data):
        cache = {}
        relations = {}
        for c in data:
            relations.setdefault(c['parent_competition_id'], []).append(c['id'])
            if c['slug'] == 'all':
                relations[c['id']] = [
                    d['id'] for d in data 
                    if d['type'] == c['type'] 
                    and d['year'] == c['year'] 
                    and d['id'] != c['id']
                ]

        cache = {
            c['id']: {
                'slug': c['slug'],
                'type': c['type'],
                'year': c['year'],
                'parent': c['parent_competition_id'],
                'children': relations.get(c['id'], [])
            }
            for c in data
        }
        return cache

    @staticmethod
    def _get_path_type(ctype: str):
        if ctype in ['semifinal','regional','sanctional']:
            return ctype + 's'
        elif ctype == 'basic':
            return 'basicparent'
        else:
            return ctype

    @staticmethod
    def _build_leaderboard_url(year: int, path_type: str):
        url_path = '/'.join([
            '',
            'leaderboards',
            'v2',
            'competitions',
            path_type,
            str(year),
            'leaderboards'
        ])
        return url_path

    @staticmethod
    def _build_params(
        comp_id: int, 
        comp_type: str, 
        div_id: int,
        scaled: int = 0, 
        page: int = 1
    ):
        params = {}
        if comp_type in ['regional','sanctional', 'semifinal']:
            params[comp_type] = comp_id

        if comp_type not in ['regional','sanctional']:
            params['page'] = page

        if comp_type == 'open':
            params['scaled'] = scaled

        if div_id is not None:
            params['division'] = div_id

        return params

    def fetch_competitions(self):
        data = self._request_json("/competitions/v1/competitions")
        self._cache = self._build_cache(data)
        return data

    def fetch_leaderboard_page(
        self, 
        comp_id: int, 
        div_id: int | None = None, 
        page: int = 1
    ):
        if self._cache is None:
            self._cache = self._build_cache(self.fetch_competitions())

        comp = self._cache.get(comp_id)
        if comp is None:
            raise CompetitionNotFound(f"Competition {comp_id} not found")

        if len(comp['children']) > 0:
            raise InvalidCompetition(f"Competition {comp_id} is a parent competition with no leaderboard, use one of its children instead (see self._cache)")
        
        year = comp['year']
        comp_type = comp['type']
        path_type = self._get_path_type(comp_type)
        url_path = self._build_leaderboard_url(year, path_type)
        params = self._build_params(comp_id=comp_id, div_id=div_id, comp_type=comp_type, page=page)

        try:
            return self._request_json(url_path, params=params)
        ## Avoiding a hard coded skipping of these comps in case they ever become available in the future, 
        ## they are currently not available even though the API and website have working links with no data
        ## therefore we'll attempt to fetch the data and raise with a more specific error message
        except HTTPError as e:
            if str(e).startswith('4') and comp_id in [39, 45, 48, 51]:
                raise InvalidCompetition(f"Sanctional competition {comp_id} leaderboard is not availalble on games.crossfit.com")
            else:
                raise e
                