import pytest


@pytest.fixture
def sample_competitions():
    """Minimal competition list covering parent/child and leaf comps."""
    # Put the "all" parent after its children so _build_cache's
    # all-slug overwrite is the final children list (not appended again).
    return [
        {
            "id": 2,
            "slug": "open",
            "type": "open",
            "year": 2024,
            "parent_competition_id": 1,
        },
        {
            "id": 1,
            "slug": "all",
            "type": "open",
            "year": 2024,
            "parent_competition_id": None,
        },
        {
            "id": 10,
            "slug": "games",
            "type": "games",
            "year": 2024,
            "parent_competition_id": None,
        },
        {
            "id": 39,
            "slug": "unavailable-sanctional",
            "type": "sanctional",
            "year": 2023,
            "parent_competition_id": None,
        },
    ]
