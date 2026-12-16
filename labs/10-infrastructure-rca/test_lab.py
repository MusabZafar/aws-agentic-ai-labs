import json

import pytest


def test_correlation(lab, demo):
    events = json.loads(lab.SAMPLE.read_text())
    result = lab.analyze(demo, events[::-1])
    assert result["metrics"]["peak"]["id"] == "E4"
    assert result["metrics"]["last_deploy_before_peak"]["id"] == "E2"
    assert "E6" in result["report"]["evidence"]


def test_unknown_evidence(lab, demo):
    demo.structured = lambda *_: lab.Report(
        hypothesis="a", alternative="b", evidence=["E99"], next_check="c"
    )
    with pytest.raises(ValueError, match="event ID"):
        lab.analyze(demo, json.loads(lab.SAMPLE.read_text()))
