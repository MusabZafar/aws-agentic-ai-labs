"""Exercise live-mode request construction with a local SDK stub."""

import asyncio

import boto3
import pytest
from botocore.stub import ANY, Stubber

from labkit.model import Model, message
from labkit.tools import run_agent, tool


def response(content, stop):
    return {
        "output": {"message": {"role": "assistant", "content": content}},
        "stopReason": stop,
        "usage": {"inputTokens": 37, "outputTokens": 4, "totalTokens": 41},
        "metrics": {"latencyMs": 12},
    }


@pytest.fixture
def live():
    model = Model(True)
    model.id = "amazon.nova-lite-v1:0"
    model.client = boto3.client(
        "bedrock-runtime",
        region_name="us-east-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",
    )
    return model


def test_demo_cannot_invoke():
    with pytest.raises(RuntimeError, match="disabled"):
        _ = Model().client


def test_incomplete_response_rejected(live):
    with Stubber(live.client) as aws:
        aws.add_response("converse", response([{"text": "partial"}], "max_tokens"))
        with pytest.raises(ValueError, match="token limit"):
            live.ask("test", demo="unused")


def test_converse_parameters_and_usage(live):
    params = {
        "modelId": live.id,
        "messages": [message("hello")],
        "system": [{"text": "be concise"}],
        "inferenceConfig": {"temperature": 0.2, "maxTokens": 100},
    }
    with Stubber(live.client) as aws:
        aws.add_response("converse", response([{"text": "hi"}], "end_turn"), params)
        result = live.ask("hello", system="be concise", demo="unused", temperature=0.2, limit=100)
        assert result.text == "hi" and result.input_tokens == 37
        aws.assert_no_pending_responses()


def test_round_trip_matches_tool_id(live):
    tools = [tool("lookup", "Read a value", {"type": "object", "properties": {}})]
    params = {
        "modelId": live.id,
        "toolConfig": {"tools": tools},
        "system": ANY,
        "inferenceConfig": ANY,
    }
    call = {"toolUse": {"name": "lookup", "input": {}, "toolUseId": "abc"}}
    result = {
        "toolResult": {"toolUseId": "abc", "status": "success", "content": [{"json": {"count": 3}}]}
    }
    messages = [
        message("count"),
        {"role": "assistant", "content": [call]},
        {"role": "user", "content": [result]},
    ]

    async def lookup(name, args):
        return {"count": 3}

    with Stubber(live.client) as aws:
        aws.add_response(
            "converse", response([call], "tool_use"), {**params, "messages": messages[:1]}
        )
        aws.add_response(
            "converse", response([{"text": "three"}], "end_turn"), {**params, "messages": messages}
        )
        output = asyncio.run(run_agent(live, "count", tools, lookup, ("lookup", {})))
        assert output["answer"] == "three"
        aws.assert_no_pending_responses()
