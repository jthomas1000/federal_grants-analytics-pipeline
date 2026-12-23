"""Tests for the social synthetic generator (the grants extractor has its
own test file, test_extract_grants.py, since it reads a CSV rather than
generating data)."""
from extract.generate_synthetic_social import fetch_social_insights


def test_social_generator_is_deterministic_with_seed():
    run1 = fetch_social_insights("2026-08-01", "2026-08-02", seed=1)
    run2 = fetch_social_insights("2026-08-01", "2026-08-02", seed=1)
    assert run1 == run2


def test_social_generator_covers_all_metrics_and_days():
    blocks = fetch_social_insights("2026-08-01", "2026-08-03", seed=1)
    metric_names = {b["name"] for b in blocks}
    assert metric_names == {"page_impressions", "page_engaged_users", "page_post_engagements"}
    for block in blocks:
        assert len(block["values"]) == 3  # 3 days in range


def test_social_generator_varies_by_day_and_matches_across_ranges():
    # The DAG asks for one day at a time, so single-day calls must not all
    # return the same numbers, and must agree with a multi-day call.
    days = ["2026-08-01", "2026-08-02", "2026-08-03"]
    single = [fetch_social_insights(d, d)[0]["values"][0]["value"] for d in days]
    combined = [v["value"] for v in fetch_social_insights(days[0], days[-1])[0]["values"]]
    assert len(set(single)) > 1
    assert single == combined
