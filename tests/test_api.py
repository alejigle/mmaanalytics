from api import main


def test_health_endpoint_exposes_dataset_counts():
    payload = main.health()

    assert payload["ok"] is True
    assert payload["counts"]["fights"] >= 1000
    assert payload["counts"]["fighter_profiles"] >= 25


def test_project_data_endpoint_matches_dashboard_contract():
    payload = main.project_data()

    assert "_api" in payload
    assert "summary" in payload
    assert "fights" in payload
    assert "fighterProfiles" in payload


def test_matchup_endpoint_returns_probabilities():
    payload = main.matchup(fighter_a="Islam Makhachev", fighter_b="Ilia Topuria")

    assert payload["fighter_a"]["fighter_name"] == "Islam Makhachev"
    assert payload["fighter_b"]["fighter_name"] == "Ilia Topuria"
    assert 0 < payload["probability_a"] < 1
    assert 0 < payload["probability_b"] < 1
