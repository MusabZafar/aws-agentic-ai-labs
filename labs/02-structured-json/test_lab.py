from unittest.mock import Mock

import pytest
from pydantic import ValidationError


def test_ticket(lab, demo):
    result = lab.extract(demo, lab.DEFAULT)
    assert (result.contact, result.priority) == ("Maya", "high")


def test_retry(lab, demo):
    valid = lab.extract(demo, lab.DEFAULT)
    demo.ask = Mock(side_effect=[Mock(text="broken"), Mock(text=valid.model_dump_json())])
    assert lab.extract(demo, lab.DEFAULT) == valid
    assert len(demo.ask.call_args.kwargs["history"]) == 2


def test_fails_closed(lab, demo):
    demo.ask = Mock(return_value=Mock(text='{"priority":"urgent"}'))
    with pytest.raises(ValidationError):
        lab.extract(demo, lab.DEFAULT)
    assert demo.ask.call_count == 2
