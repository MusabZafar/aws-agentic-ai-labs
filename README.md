# AWS agentic AI labs

Choose any of the 15 Python labs below. Each folder has a runnable `main.py`, its own instructions and tests, and local sample data where needed. No lab depends on another lab's output.

## Run your first lab

Use [uv](https://docs.astral.sh/uv/getting-started/installation/) from the repository root. The project pins Python 3.12 and locks dependencies in `uv.lock`. The first sync needs package access.

```powershell
uv sync --locked
uv run labs/01-text-generation/main.py
uv run labs/01-text-generation/main.py --help
```

**Default runs use simulated model responses.** The examples exercise real Python workflows, PDF extraction, retrieval, SQLite storage, LangGraph, MCP and tracing. Local responses come from fixtures or simple rules and may be inaccurate for custom inputs. Offline token counts are estimates. You can inspect the shared [model client](labkit/model.py), [retrieval code](labkit/evidence.py) and [tool loop](labkit/tools.py).

## Lab directory

| Lab | Implementation | Difficulty | What you practice |
| --- | --- | --- | --- |
| 01 | [Amazon Bedrock text generation](labs/01-text-generation/README.md) | Beginner | Control a Converse request and read its usage. |
| 02 | [Structured JSON generation](labs/02-structured-json/README.md) | Beginner | Validate a support ticket and retry malformed JSON. |
| 03 | [PDF question answering with citations](labs/03-pdf-qa/README.md) | Beginner | Find and verify a quote on the right PDF page. |
| 04 | [RAG with Amazon Bedrock](labs/04-rag/README.md) | Intermediate | Embed, rank and cite Markdown passages. |
| 05 | [Tool-calling AI agent](labs/05-tool-agent/README.md) | Intermediate | Validate inventory lookups and return tool results. |
| 06 | [LangGraph with Amazon Bedrock](labs/06-langgraph/README.md) | Intermediate | Route a request to a specialist node. |
| 07 | [MCP server integration](labs/07-mcp/README.md) | Intermediate | Discover and call a local server over stdio. |
| 08 | [Multi-agent orchestration](labs/08-multi-agent/README.md) | Advanced | Combine two reviewers’ decisions. |
| 09 | [Human-in-the-loop workflows](labs/09-human-approval/README.md) | Advanced | Pause, inspect and approve a local draft. |
| 10 | [AI-powered infrastructure RCA](labs/10-infrastructure-rca/README.md) | Advanced | Correlate a deployment with an error spike. |
| 11 | [Agent memory and context management](labs/11-memory/README.md) | Advanced | Recall preferences within a context budget. |
| 12 | [AgentCore deployment](labs/12-agentcore/README.md) | Advanced | Test, package, deploy and invoke an HTTP runtime. |
| 13 | [AI agent observability](labs/13-observability/README.md) | Advanced | Inspect OpenTelemetry spans for a turn. |
| 14 | [AI agent evaluation](labs/14-evaluation/README.md) | Advanced | Score tool routing and exact answers against labeled cases. |
| 15 | [Token and cost optimization](labs/15-cost-optimization/README.md) | Advanced | Compare token use, cost and accuracy. |

## Connect to AWS

Open the root `.env` in your editor. On a fresh clone, copy [.env.example](.env.example) to `.env` first. Paste an [Amazon Bedrock API key](https://docs.aws.amazon.com/bedrock/latest/userguide/api-keys-use.html) after `AWS_BEARER_TOKEN_BEDROCK=` without a Bearer prefix. Save the file, then run one live example.

```powershell
uv run labs/01-text-generation/main.py --live
```

The same file works from every lab directory. Shell settings take precedence. The loader accepts only the Bedrock key, authentication mode, region and model settings. Keep `.env` private. Git ignores it, and Lab 12 excludes it from the deployment ZIP. Use short-lived credentials or a managed role in hosted environments.

The default `BEDROCK_AUTH=api_key` requires a key for live inference. To use the AWS credential chain instead, clear any exported bearer token and select IAM mode. For example, with a configured sandbox profile, run the following in PowerShell.

```powershell
$env:BEDROCK_AUTH = "iam"
$env:AWS_PROFILE = "your-sandbox-profile"
$env:AWS_REGION = "us-east-1"
$env:BEDROCK_MODEL_ID = "amazon.nova-lite-v1:0"
uv run labs/01-text-generation/main.py --live
```

The client uses `AWS_REGION`, then `AWS_DEFAULT_REGION`, then `us-east-1`. Choose a [model or inference profile supported in your region](https://docs.aws.amazon.com/bedrock/latest/userguide/models-supported.html). The example uses [Nova Lite](https://docs.aws.amazon.com/bedrock/latest/userguide/bedrock-runtime_example_bedrock-runtime_Converse_AmazonNovaText_section.html). [Converse](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html) requires `bedrock:InvokeModel` on the relevant resources. Labs 05 and 07 require tool support. Lab 04 also invokes Titan Text Embeddings V2. Lab 12 has [additional deployment prerequisites](labs/12-agentcore/README.md).

**Live requests may incur charges.** They send prompts and relevant inputs to AWS. Use fictional or approved data only. Lab 04 embeds the entire selected corpus on each live run. Lab 11 includes saved preferences and recent messages. Multi-step labs issue multiple requests and schema validation can trigger one correction request. Lab 12 only creates resources with `deploy --live`. Building its ZIP downloads dependencies.

## Operating limits

Lab 12 uses IAM for deployment, S3 and AgentCore invocation. Its hosted application uses the runtime execution role. A Bedrock API key alone cannot provision it. See the [deployment steps](labs/12-agentcore/README.md).

These labs are single-user reference applications. Before a shared rollout, enforce caller identity and per-user authorization at the service boundary, replace local SQLite files with access-controlled persistent storage, and set account budgets and alarms. Validate the model, quotas, latency and failure behavior in your AWS environment. The offline checks cannot certify those properties.

## Verify locally

```powershell
uv run pytest -q
uv run pytest -q labs/05-tool-agent
uv run smoke.py
uv run ruff check
uv run ruff format --check
```

The test suite includes SDK stubs. The smoke runner launches the 15 default CLIs and uses temporary databases. Neither verifies account access or hosted model behavior. Lab 09 and 11 normally keep plain-text SQLite data under each lab's ignored `.state/` folder. Use a separate `--db` path for experiments.

If a script cannot import `labkit`, run `uv sync --locked` at the root and use `uv run`. For an AWS access error, check the active account, region, model ID and invoke permissions. For a validation error from a live structured response, inspect the lab's schema and try a model that follows JSON instructions reliably.
