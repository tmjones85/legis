from app.seed_data import SEED_ITEMS, LOCAL_SEED_ITEMS, SEED_COVERAGE


def test_seed_contains_required_sources():
    levels = {item["jurisdiction_level"] for item in SEED_ITEMS}
    assert {"federal", "state"}.issubset(levels)
    assert len(LOCAL_SEED_ITEMS) >= 5
    assert len(SEED_COVERAGE) >= 5
