# Lab 13 · AI agent observability

**Advanced** · Inspect OpenTelemetry spans for a turn.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/13-observability`, try the following in PowerShell.

```powershell
uv run main.py --service checkout --output traces.jsonl
uv run main.py --service missing --output traces.jsonl
```

The first run produces a parent agent turn with lookup and chat children. Compare their trace ID, parent ID, duration and token counts. OpenTelemetry's default success status is `UNSET`. A missing service ends the turn before chat, records an error and returns exit code 1.

The optional JSON Lines file receives one record per span. Inspect it for error types and usage. The CLI prints the answer separately. Spans omit raw prompts, answers and exception messages. Live mode records Bedrock usage. The exporter is local and requires no CloudWatch setup.

## Verify

```powershell
uv run pytest -q test_lab.py
```

For a billable Bedrock run, [configure AWS](../../README.md#connect-to-aws) and use `uv run main.py --live`. The default demo simulates model responses.

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
