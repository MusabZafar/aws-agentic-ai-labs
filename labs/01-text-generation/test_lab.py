import pytest


def test_text_and_usage(lab, demo):
    result = lab.generate(demo, lab.DEFAULT, 0.3, 180)
    assert "Retrieval" in result.text and result.input_tokens > 0 and result.stop == "end_turn"


def test_invalid_temperature(lab, demo):
    with pytest.raises(ValueError):
        lab.generate(demo, "hello", 2, 100)
