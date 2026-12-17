import json


def test_parent_and_tokens(lab, demo):
    lookup, chat, root = lab.trace(demo, "search")["spans"]
    assert lookup["trace_id"] == chat["trace_id"] == root["trace_id"]
    assert lookup["parent_id"] == chat["parent_id"] == root["span_id"]
    assert chat["attributes"]["gen_ai.usage.input_tokens"] > 0
    assert "operational" not in json.dumps(chat)


def test_error_redaction(lab, demo):
    data = lab.trace(demo, "private-example")
    assert data["spans"][-1]["status"] == "ERROR"
    assert "private-example" not in json.dumps(data)
