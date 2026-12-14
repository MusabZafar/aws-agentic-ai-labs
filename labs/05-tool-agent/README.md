# Lab 05 · Tool-calling AI agent

**Intermediate** · Validate inventory lookups and return tool results.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/05-tool-agent`, try the following in PowerShell.

```powershell
uv run main.py
uv run main.py --sku B200
uv run main.py --sku Z999
```

A100 has 12 units. Compare B200's known zero with the error for an unknown SKU. Follow the request in [the tool loop](../../labkit/tools.py). It checks the tool name and JSON Schema, then sends the tool result back with the matching call ID.

The inventory is read-only and local in both modes. Live mode lets Bedrock choose tool calls, with a four-call ceiling. Try a malformed SKU to see input validation before dispatch.

## Verify

```powershell
uv run pytest -q test_lab.py
```

For a billable Bedrock run, [configure AWS](../../README.md#connect-to-aws) and use `uv run main.py --live`. The default demo simulates model responses.

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
