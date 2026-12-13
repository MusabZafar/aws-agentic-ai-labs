"""Intercept requests after SDK signing and before any network I/O."""

import os

import pytest
from botocore.httpsession import URLLib3Session

from labkit import config
from labkit.model import Model


@pytest.fixture
def env(tmp_path, monkeypatch):
    path = tmp_path / ".env"
    monkeypatch.setattr(config, "ENV_FILE", path)
    for name in (
        config.TOKEN,
        "BEDROCK_AUTH",
        "BEDROCK_MODEL_ID",
        "AWS_PROFILE",
        "AWS_DEFAULT_PROFILE",
        "AWS_REGION",
        "AWS_DEFAULT_REGION",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv(config.TOKEN, "")
    monkeypatch.setenv("AWS_EC2_METADATA_DISABLED", "true")
    monkeypatch.setenv("AWS_CONFIG_FILE", str(tmp_path / "empty-config"))
    monkeypatch.setenv("AWS_SHARED_CREDENTIALS_FILE", str(tmp_path / "empty-credentials"))
    monkeypatch.setattr(URLLib3Session, "send", lambda *_: pytest.fail("Unexpected network call"))
    return path


def test_key_required_only_for_live(env):
    env.write_text("AWS_BEARER_TOKEN_BEDROCK=\n")
    assert Model().ask("hi", demo="ok").text == "ok"
    with pytest.raises(ValueError, match="root .env"):
        _ = Model(True).client


def test_env_precedence(env, monkeypatch):
    env.write_text(
        "AWS_BEARER_TOKEN_BEDROCK=file-key\nAWS_REGION=us-west-2\nBEDROCK_MODEL_ID=file-model"
    )
    monkeypatch.setenv(config.TOKEN, "shell-key")
    monkeypatch.setenv("BEDROCK_MODEL_ID", "shell-model")
    config.configure_auth()
    assert os.environ[config.TOKEN] == "shell-key"
    assert config.model_id() == "shell-model"
    assert config.region() == "us-west-2"


def test_iam_ignores_file_key(env):
    env.write_text("BEDROCK_AUTH=iam\nAWS_BEARER_TOKEN_BEDROCK=file-key")
    config.configure_auth()
    assert not os.environ.get(config.TOKEN)


def test_bad_format_does_not_print_token(env):
    env.write_text("AWS_BEARER_TOKEN_BEDROCK=Bearer secret-value")
    with pytest.raises(ValueError) as error:
        config.configure_auth()
    assert "secret-value" not in str(error.value)


@pytest.mark.parametrize("operation", ["converse", "invoke_model"])
def test_sdk_bearer_auth(env, operation, monkeypatch):
    env.write_text("AWS_BEARER_TOKEN_BEDROCK=unit-test-token\nAWS_REGION=us-west-2")
    monkeypatch.chdir(env.parent.parent)
    client = Model(True).client

    class Intercepted(Exception):
        pass

    def intercept(request, **kwargs):
        assert request.headers["Authorization"] == b"Bearer unit-test-token"
        assert request.url.startswith("https://bedrock-runtime.us-west-2.amazonaws.com/")
        raise Intercepted

    client.meta.events.register("before-send.bedrock-runtime.*", intercept)
    with pytest.raises(Intercepted):
        if operation == "converse":
            client.converse(
                modelId="amazon.nova-lite-v1:0",
                messages=[{"role": "user", "content": [{"text": "hello"}]}],
            )
        else:
            client.invoke_model(modelId="amazon.titan-embed-text-v2:0", body=b"{}")
