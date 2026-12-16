from unittest.mock import Mock

from botocore.exceptions import ClientError
from botocore.session import get_session
from botocore.validate import validate_parameters
from starlette.testclient import TestClient


def test_contract(lab):
    data = lab.local("hello")
    assert data["health"]["status"] == "Healthy"
    assert "hello" in data["result"]["answer"]
    with TestClient(lab.application()) as client:
        assert client.post("/invocations", json={}).status_code == 400
        assert client.post("/invocations", content=b"x" * 65537).status_code == 413


def test_hosted_contract(lab, monkeypatch):
    monkeypatch.setenv("LAB_MODEL", "test-model")
    sdk = Mock()
    sdk.converse.return_value = {
        "output": {"message": {"content": [{"text": "ok"}]}},
        "stopReason": "end_turn",
    }
    with TestClient(lab.application(True, client=sdk)) as client:
        assert client.post("/invocations", json={"prompt": "hi"}).json() == {"answer": "ok"}
        sdk.converse.return_value["stopReason"] = "max_tokens"
        assert client.post("/invocations", json={"prompt": "hi"}).status_code == 502
        sdk.converse.side_effect = ClientError(
            {"Error": {"Code": "ThrottlingException", "Message": "private detail"}}, "Converse"
        )
        response = client.post("/invocations", json={"prompt": "hi"})
        assert response.status_code == 503 and "private detail" not in response.text


def test_request_matches_sdk(lab):
    operation = (
        get_session()
        .get_service_model("bedrock-agentcore-control")
        .operation_model("CreateAgentRuntime")
    )
    params = lab.creation(
        "Lab12Assistant", "arn:aws:iam::123456789012:role/Agent", "sample-bucket", "lab12/agent.zip"
    )
    validate_parameters(params, operation.input_shape)
    assert params["agentRuntimeArtifact"]["codeConfiguration"]["entryPoint"] == ["agent.py"]
