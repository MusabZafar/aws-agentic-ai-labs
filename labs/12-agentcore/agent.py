"""The complete AgentCore application. Only this file and dependencies are packaged."""

import json
import os
import time

import boto3
import uvicorn
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse
from starlette.routing import Route

MAX_BODY = 65536


def generate(client, prompt):
    result = client.converse(
        modelId=os.environ["LAB_MODEL"],
        system=[{"text": "You are a concise AWS learning assistant."}],
        messages=[{"role": "user", "content": [{"text": prompt}]}],
        inferenceConfig={"maxTokens": 200, "temperature": 0.1},
    )
    text = " ".join(b["text"] for b in result["output"]["message"]["content"] if "text" in b)
    if not text.strip() or result["stopReason"] not in ("end_turn", "stop_sequence"):
        raise ValueError("Incomplete response")
    return text


async def ping(request):
    return JSONResponse({"status": "Healthy", "time_of_last_update": int(time.time())})


async def invoke(request):
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_BODY:
            return JSONResponse({"error": "Request too large"}, status_code=413)
        body.extend(chunk)
    try:
        data = json.loads(body)
    except (ValueError, RecursionError):
        data = None
    prompt = data.get("prompt") if isinstance(data, dict) else None
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 4000:
        return JSONResponse({"error": "Provide a prompt of 1 to 4000 characters"}, status_code=400)
    if request.app.state.live:
        try:
            answer = await run_in_threadpool(generate, request.app.state.client, prompt)
        except (ClientError, BotoCoreError):
            return JSONResponse({"error": "Model service unavailable"}, status_code=503)
        except ValueError:
            return JSONResponse({"error": "Incomplete model response"}, status_code=502)
    else:
        answer = "Offline demo received: " + prompt
    return JSONResponse({"answer": answer})


def application(live=False, *, client=None):
    app = Starlette(routes=[Route("/ping", ping), Route("/invocations", invoke, methods=["POST"])])
    app.state.live = live
    if live:
        app.state.client = client or boto3.Session().client(
            "bedrock-runtime",
            region_name=os.environ["LAB_REGION"],
            config=Config(
                connect_timeout=5,
                read_timeout=60,
                max_pool_connections=40,
                retries={"mode": "standard", "total_max_attempts": 3},
            ),
        )
    return app


if __name__ == "__main__":
    live = os.getenv("LAB_LIVE") == "1"
    uvicorn.run(
        application(live),
        host="0.0.0.0" if live else "127.0.0.1",
        port=8080,
        limit_concurrency=64,
        access_log=False,
    )
