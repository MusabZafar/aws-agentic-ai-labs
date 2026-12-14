# AWS agentic AI labs

Six independent beginner and intermediate labs with runnable examples, instructions and tests.

## Run your first lab

Use [uv](https://docs.astral.sh/uv/getting-started/installation/) from the repository root. The project pins Python 3.12 and locks dependencies in `uv.lock`. The first sync needs package access.

```powershell
uv sync --locked
uv run labs/01-text-generation/main.py
uv run labs/01-text-generation/main.py --help
```

**Default runs use simulated model responses.** The PDF lab performs real text extraction and citation checks. Offline token counts are estimates.

## Lab directory

| Lab | Implementation | Difficulty | What you practice |
| --- | --- | --- | --- |
| 01 | [Amazon Bedrock text generation](labs/01-text-generation/README.md) | Beginner | Control a Converse request and read its usage. |
| 02 | [Structured JSON generation](labs/02-structured-json/README.md) | Beginner | Validate a support ticket and retry malformed JSON. |
| 03 | [PDF question answering with citations](labs/03-pdf-qa/README.md) | Beginner | Find and verify a quote on the right PDF page. |
| 04 | [RAG with Amazon Bedrock](labs/04-rag/README.md) | Intermediate | Embed, rank and cite Markdown passages. |
| 05 | [Tool-calling AI agent](labs/05-tool-agent/README.md) | Intermediate | Validate inventory lookups and return tool results. |
| 06 | [LangGraph with Amazon Bedrock](labs/06-langgraph/README.md) | Intermediate | Route a request to a specialist node. |

## Connect to AWS

Open the root `.env` in your editor. On a fresh clone, copy [.env.example](.env.example) to `.env` first. Paste an [Amazon Bedrock API key](https://docs.aws.amazon.com/bedrock/latest/userguide/api-keys-use.html) after `AWS_BEARER_TOKEN_BEDROCK=` without a Bearer prefix. Save the file, then run one live example.

```powershell
uv run labs/01-text-generation/main.py --live
```

The same file works from every lab directory. Shell settings take precedence. The loader accepts only the Bedrock key, authentication mode, region and model settings. Keep `.env` private. Git ignores it. Use short-lived credentials or a managed role in hosted environments.

The default `BEDROCK_AUTH=api_key` requires a key for live inference. To use the AWS credential chain instead, clear any exported bearer token and select IAM mode. For example, with a configured sandbox profile, run the following in PowerShell.

```powershell
$env:BEDROCK_AUTH = "iam"
$env:AWS_PROFILE = "your-sandbox-profile"
$env:AWS_REGION = "us-east-1"
$env:BEDROCK_MODEL_ID = "amazon.nova-lite-v1:0"
uv run labs/01-text-generation/main.py --live
```

The client uses `AWS_REGION`, then `AWS_DEFAULT_REGION`, then `us-east-1`. Choose a [model or inference profile supported in your region](https://docs.aws.amazon.com/bedrock/latest/userguide/models-supported.html). The example uses [Nova Lite](https://docs.aws.amazon.com/bedrock/latest/userguide/bedrock-runtime_example_bedrock-runtime_Converse_AmazonNovaText_section.html). [Converse](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html) requires `bedrock:InvokeModel` on the relevant resources.

**Live requests may incur charges.** Lab 03 sends the question and selected PDF passages to Bedrock. Lab 04 sends the selected corpus to Titan Text Embeddings V2 on each live run. Lab 05 requires a model that supports tool calls. Lab 06 uses separate requests for classification and response generation. Use only approved data.

## Verify locally

```powershell
uv run pytest -q
uv run ruff check
uv run ruff format --check
```

Offline tests do not verify account access or hosted model behavior.

If a script cannot import `labkit`, run `uv sync --locked` at the root and use `uv run`. For an AWS access error, check the active account, region, model ID and invoke permissions. For a validation error from a live structured response, inspect the lab's schema and try a model that follows JSON instructions reliably.
