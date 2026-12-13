"""One Bedrock boundary. A demo only substitutes the model response."""

import argparse
import json
import re
from dataclasses import asdict, dataclass
from functools import cached_property
from typing import Any

from pydantic import BaseModel, ValidationError

from labkit.config import configure_auth, model_id, region


def parser(description: str):
    cli = argparse.ArgumentParser(description=description)
    cli.add_argument("--live", action="store_true", help="Send requests to AWS (billable)")
    return cli


def show(data):
    print(json.dumps(data, indent=2, default=str))


def message(text: str, role="user"):
    return {"role": role, "content": [{"text": text}]}


def estimate(text: str):
    """Local teaching estimate. Real tokenizer counts depend on the model."""
    return len(re.findall(r"\w+|[^\w\s]", text))


@dataclass
class Reply:
    text: str
    input_tokens: int
    output_tokens: int
    stop: str

    def report(self):
        return asdict(self)


class Model:
    def __init__(self, live=False):
        self.live = live
        self.id = model_id() if live else "demo"

    @property
    def mode(self):
        return self.id if self.live else "offline demo (simulated model, estimated tokens)"

    @cached_property
    def client(self):
        if not self.live:
            raise RuntimeError("AWS is disabled in demo mode")
        import boto3
        from botocore.config import Config

        configure_auth()
        return boto3.Session().client(
            "bedrock-runtime",
            region_name=region(),
            config=Config(
                connect_timeout=5,
                read_timeout=60,
                retries={"mode": "standard", "total_max_attempts": 3},
            ),
        )

    def converse(self, messages, *, demo, system="", limit=512, temperature=0.0, tools=None):
        params: dict[str, Any] = {
            "modelId": self.id,
            "messages": messages,
            "inferenceConfig": {"maxTokens": limit, "temperature": temperature},
        }
        if system:
            params["system"] = [{"text": system}]
        if tools:
            params["toolConfig"] = {"tools": tools}
        if self.live:
            return self.client.converse(**params)
        output = message(demo, "assistant") if isinstance(demo, str) else demo
        stop = "tool_use" if any("toolUse" in b for b in output["content"]) else "end_turn"
        return {
            "output": {"message": output},
            "stopReason": stop,
            "usage": {
                "inputTokens": estimate(json.dumps(messages)) + estimate(system),
                "outputTokens": estimate(demo if isinstance(demo, str) else json.dumps(output)),
            },
        }

    def ask(self, prompt, *, demo, history=(), allow_partial=False, **kwargs) -> Reply:
        if not prompt.strip():
            raise ValueError("Prompt must contain text.")
        raw = self.converse([*history, message(prompt)], demo=demo, **kwargs)
        usage = raw["usage"]
        text = "\n".join(b["text"] for b in raw["output"]["message"]["content"] if "text" in b)
        if raw["stopReason"] == "max_tokens" and not allow_partial:
            raise ValueError("Model output exceeded its token limit. Shorten the request.")
        if not text.strip() or raw["stopReason"] not in ("end_turn", "max_tokens", "stop_sequence"):
            raise ValueError(f"Generation stopped without usable text ({raw['stopReason']})")
        return Reply(text.strip(), usage["inputTokens"], usage["outputTokens"], raw["stopReason"])

    def structured[T: BaseModel](self, schema: type[T], prompt: str, demo: dict) -> T:
        system = (
            "Respond only with one JSON value matching this JSON Schema. "
            "No Markdown or commentary.\n" + json.dumps(schema.model_json_schema())
        )
        history = []
        for attempt in range(2):
            raw = self.ask(prompt, demo=json.dumps(demo), history=history, system=system).text
            try:
                return schema.model_validate_json(raw, strict=True)
            except ValidationError as error:
                if attempt:
                    raise
                history = [message(prompt), message(raw, "assistant")]
                prompt = "Correct your JSON. Validation errors: " + error.json(include_input=False)
        raise AssertionError("unreachable")
