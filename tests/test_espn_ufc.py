from src.espn_ufc import normalize_many_scoreboards


def test_espn_normalization_builds_analytics_and_activity():
    payload = {
        "_query_dates": "2026",
        "events": [
            {
                "id": "evt1",
                "name": "UFC Test Night",
                "shortName": "Test Night",
                "date": "2026-06-15T00:00Z",
                "season": {"year": 2026},
                "competitions": [
                    {
                        "id": "fight1",
                        "startDate": "2026-06-15T00:00Z",
                        "type": {"abbreviation": "Lightweight"},
                        "status": {"type": {"description": "Final", "state": "post", "completed": True}},
                        "venue": {"fullName": "Test Arena", "address": {"city": "Las Vegas", "country": "USA"}},
                        "broadcast": "ESPN+",
                        "competitors": [
                            {
                                "id": "a1",
                                "order": 1,
                                "winner": True,
                                "athlete": {"id": "a1", "displayName": "Winner One", "shortName": "W. One", "flag": {"alt": "USA"}},
                                "records": [{"type": "total", "summary": "10-1-0"}],
                            },
                            {
                                "id": "a2",
                                "order": 2,
                                "winner": False,
                                "athlete": {"id": "a2", "displayName": "Fighter Two", "shortName": "F. Two", "flag": {"alt": "Brazil"}},
                                "records": [{"type": "total", "summary": "8-3-0"}],
                            },
                        ],
                    }
                ],
            }
        ],
        "leagues": [],
    }

    tables = normalize_many_scoreboards([payload])

    assert len(tables["espn_ufc_analytics_fights"]) == 1
    assert tables["espn_ufc_analytics_fights"].loc[0, "method_group"] == "Final"
    assert tables["espn_ufc_analytics_fights"].loc[0, "winner_name"] == "Winner One"
    assert len(tables["espn_ufc_fighter_activity"]) == 2
    assert set(tables["espn_ufc_fighter_activity"]["athlete_name"]) == {"Winner One", "Fighter Two"}
