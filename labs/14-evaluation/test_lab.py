import json
from unittest.mock import Mock

import pytest


def test_invalid_case_stops_batch_before_billing(lab):
    cases = json.loads(lab.CASES.read_text())
    model = Mock()
    with pytest.raises(ValueError, match="Each case"):
        lab.evaluate(model, [*cases, {"id": "bad"}])
    model.structured.assert_not_called()


def test_golden_set(lab, demo):
    cases = json.loads(lab.CASES.read_text())
    assert lab.evaluate(demo, cases)["pass_rate"] == 1
    cases[0]["expected_answer"] = "intentionally wrong"
    result = lab.evaluate(demo, cases)
    assert result["pass_rate"] < 1
    assert result["accuracy"]["tool"] == 1
