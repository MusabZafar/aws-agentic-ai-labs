"""Read only supported settings from the repository root, independent of the working directory."""

import os
from pathlib import Path

from dotenv import dotenv_values

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
TOKEN = "AWS_BEARER_TOKEN_BEDROCK"


def settings():
    return dotenv_values(ENV_FILE, interpolate=False, encoding="utf-8-sig")


def region():
    return (
        os.getenv("AWS_REGION")
        or os.getenv("AWS_DEFAULT_REGION")
        or settings().get("AWS_REGION")
        or "us-east-1"
    )


def model_id():
    return (
        os.getenv("BEDROCK_MODEL_ID")
        or settings().get("BEDROCK_MODEL_ID")
        or "amazon.nova-lite-v1:0"
    )


def configure_auth():
    """Select credentials only at the live Bedrock boundary, before Boto3 creates its client."""
    values = settings()
    mode = os.getenv("BEDROCK_AUTH") or values.get("BEDROCK_AUTH") or "api_key"
    if mode == "iam":
        if os.getenv(TOKEN):
            raise ValueError("Unset AWS_BEARER_TOKEN_BEDROCK in the shell before using IAM mode.")
        return
    if mode != "api_key":
        raise ValueError("BEDROCK_AUTH must be api_key or iam.")
    key = os.getenv(TOKEN) or values.get(TOKEN)
    if not key:
        raise ValueError(
            "Add AWS_BEARER_TOKEN_BEDROCK to the root .env file or select BEDROCK_AUTH=iam."
        )
    if not key.isascii() or not key.isprintable() or any(ch.isspace() for ch in key):
        raise ValueError(
            "Invalid Bedrock API key format. Paste only the key without a Bearer prefix."
        )
    os.environ[TOKEN] = key
