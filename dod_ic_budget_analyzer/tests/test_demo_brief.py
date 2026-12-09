"""Leadership metrics must not turn missing observations into growth."""

import pandas as pd

from analysis import demo_brief, portfolios


def test_summary_excludes_missing_programs_from_comparable_change():
    rows = pd.DataFrame([
        {"before_k": 1000., "after_k": 1500., "delta_k": 500., "flagged": False},
        {"before_k": None, "after_k": 9000., "delta_k": None, "flagged": True},
        {"before_k": 3000., "after_k": None, "delta_k": None, "flagged": True},
    ])
    summary = demo_brief.summarize(portfolios.PortfolioSnapshot({}, rows, []))
    assert summary == {
        "selected": 3, "covered": 2, "comparable": 1,
        "request_k": 10500., "delta_k": 500., "delta_pct": 50., "flagged": 2,
    }


def test_summary_preserves_absence_and_zero_baseline():
    rows = pd.DataFrame([
        {"before_k": 1000., "after_k": None, "delta_k": None, "flagged": True},
    ])
    missing = demo_brief.summarize(portfolios.PortfolioSnapshot({}, rows, []))
    assert missing["request_k"] is None
    assert missing["delta_k"] is None
    assert missing["delta_pct"] is None
    rows = pd.DataFrame([
        {"before_k": 0., "after_k": 1000., "delta_k": 1000., "flagged": True},
    ])
    zero = demo_brief.summarize(portfolios.PortfolioSnapshot({}, rows, []))
    assert zero["delta_k"] == 1000.
    assert zero["delta_pct"] is None


def test_example_is_a_portable_definition_with_no_results_or_private_notes():
    item = demo_brief.example_collection([2025, 2026, 2027], basis="constant-2025")
    root = portfolios.new_workspace()
    root["collections"] = [item]
    restored = portfolios.load_workspace(portfolios.dump_workspace(root))
    assert restored["collections"][0] == item
    assert item["settings"]["older_pb"] == 2026
    assert item["settings"]["newer_pb"] == 2027
    assert len(item["members"]) == 4
    assert "not spending forecasts" in item["notes"]
