import json
from io import BytesIO
from unittest.mock import Mock

import pytest


def test_corpus_limit_before_embedding(lab, tmp_path):
    model = Mock(live=True)
    (tmp_path / "large.md").write_text("item " * 12001)
    with pytest.raises(ValueError, match="100 passages"):
        lab.search(model, tmp_path, "test", 1)
    model.client.invoke_model.assert_not_called()


def test_search(lab, demo):
    result = lab.search(demo, lab.DATA, "rotate service keys", 1)
    assert [hit["id"] for hit in result["retrieved"]] == ["credentials.md#1"]
    assert "60 days" in result["answer"]


def test_titan(lab):
    client = Mock()
    client.invoke_model.return_value = {"body": BytesIO(b'{"embedding":[1,0]}')}
    assert lab.titan(client, ["example"]) == [[1, 0]]
    assert json.loads(client.invoke_model.call_args.kwargs["body"])["inputText"] == "example"
