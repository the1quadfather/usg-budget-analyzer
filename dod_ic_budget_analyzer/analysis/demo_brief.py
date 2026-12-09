"""Public example portfolio and coverage-aware leadership summary."""

from analysis import portfolios


EXAMPLE_MEMBERS = {
    "sof": (
        ("1160401BB", "Defense-Wide"),
        ("1160402BB", "Defense-Wide"),
        ("1160405BB", "Defense-Wide"),
        ("1160408BB", "Defense-Wide"),
    ),
    "ew": (
        ("0603275A", "Army"),
        ("0604270F", "Air Force"),
        ("0604270N", "Navy"),
        ("0604274N", "Navy"),
    ),
}
FOCUS_LABELS = {"sof": "SOCOM & SOF hardware", "ew": "Electronic warfare"}


def example_collection(cycles: list[int], *, basis: str, focus: str = "sof") -> dict:
    settings = portfolios.default_settings(cycles)
    settings["basis"] = basis
    return {
        "id": "de00000000000000000000000000000" + ("1" if focus == "sof" else "2"),
        "name": FOCUS_LABELS[focus] + " example portfolio",
        "kind": "portfolio",
        "notes": (
            "Illustrative mission-focused selection of four RDT&E programs, not a recommended "
            "investment portfolio or an estimate of addressable market. "
            "Compare annual discretionary budget-year requests, then review "
            "justification and execution evidence before making a business decision. "
            "Request changes are planning signals, not spending forecasts. "
            "Whole-program totals do not isolate small hardware, contract opportunities, "
            "or allocations to branch SOF commands."
        ),
        "members": [{"pe_number": pe, "agency": agency}
                    for pe, agency in EXAMPLE_MEMBERS[focus]],
        "settings": settings,
    }


def summarize(snapshot: portfolios.PortfolioSnapshot) -> dict:
    """Keep covered totals distinct from change in the comparable cohort."""
    rows = snapshot.rows
    comparable = rows.loc[rows["before_k"].notna() & rows["after_k"].notna()]

    def total(series):
        value = series.sum(min_count=1)
        return None if value != value else float(value)

    before_k = total(comparable["before_k"])
    delta_k = total(comparable["delta_k"])
    return {
        "selected": len(rows),
        "covered": int(rows["after_k"].notna().sum()),
        "comparable": len(comparable),
        "request_k": total(rows["after_k"]),
        "delta_k": delta_k,
        "delta_pct": (None if before_k in (None, 0) or delta_k is None
                      else delta_k / abs(before_k) * 100),
        "flagged": len(snapshot.flagged),
    }
