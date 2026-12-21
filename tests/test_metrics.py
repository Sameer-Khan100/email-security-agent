import pandas as pd
import pytest

from injection_study.modules.reporting.metrics import add_exposure, wilson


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
