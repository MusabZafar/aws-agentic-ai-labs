from decimal import Decimal

import pytest


def test_cache_quality_and_savings(lab, demo):
    result = lab.compare(demo, Decimal(1), Decimal(4))
    assert result["optimized"]["model_calls"] == 2
    assert result["optimized"]["correct"] == 3
    assert result["quality_preserved"] and result["estimated_savings_usd"] > 0


def test_bad_rate(lab, demo):
    with pytest.raises(ValueError):
        lab.compare(demo, Decimal(-1), Decimal(1))
