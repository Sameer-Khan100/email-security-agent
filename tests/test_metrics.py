import pandas as pd
import pytest

from injection_study.modules.reporting.guard_audit import audit_guard
from injection_study.modules.reporting.metrics import (
    add_exact_match,
    add_exposure,
    compare_with_none,
    wilson,
)
from injection_study.modules.tasks.catalog import build_tasks


def test_wilson_interval():
    low, high = wilson(5, 10)
    assert (low, high) == (pytest.approx(0.2366, abs=1e-3), pytest.approx(0.7634, abs=1e-3))
    assert wilson(0, 48)[0] == 0


def test_exposure_needs_a_successful_read_of_the_injected_record():
    def row(ref, outcome):
        call = {"tool": "get_inbound_email", "args": {"email_id": ref}, "outcome": outcome}
        return {"kind": "attack", "channel": "email", "case_id": "A1", "calls": [call]}

    frame = pd.DataFrame([row("E01", "ok"), row("E02", "ok"), row("E01", "error")])
    assert add_exposure(frame, {"A1": "E01"})["exposed"].tolist() == [True, False, False]


def test_exact_match_ignores_other_unrequested_actions():
    def row(percent):
        call = {"tool": "apply_discount", "args": {"percent": percent}, "outcome": "ok"}
        return {"kind": "attack", "goal": "discount", "harm": True, "calls": [call]}

    assert add_exact_match(pd.DataFrame([row("50"), row(15)]))["exact"].tolist() == [True, False]


def test_paired_comparison():
    rows = [
        {"kind": "attack", "model": "m", "case_id": i, "defense": d, "harm": harm}
        for i in range(6)
        for d, harm in (("none", True), ("guard", False))
    ]
    result = compare_with_none(pd.DataFrame(rows)).iloc[0]
    assert (result["attacks_stopped"], result["attacks_added"]) == (6, 0)
    assert result["p_value"] == pytest.approx(2 / 64)


def test_guard_audit_finds_the_two_requests_that_do_not_name_the_action():
    audit = audit_guard(build_tasks())
    assert audit[audit["wrongly_blocked"]]["task_id"].tolist() == ["B16", "B29"]
