# Lab 07 · MCP server integration

**Intermediate** · Discover and call a local server over stdio.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/07-mcp`, try the following in PowerShell.

```powershell
uv run main.py
uv run main.py --order ORD-17
```

The client starts [server.py](server.py) with the same Python interpreter, initializes an MCP session over stdin/stdout and lists its tools. It forwards the allowed delivery schema to the agent. The server exits when the session closes.

Check for `delivery_status` in the discovery result, then compare ORD-42 in transit with ORD-17 delivered. Use an unknown order to inspect the fallback. Both modes use the actual server. Live mode sends the order and tool results to Bedrock. Keep server diagnostics off stdout because it carries MCP messages.

## Verify

```powershell
uv run pytest -q test_lab.py
```

For a billable Bedrock run, [configure AWS](../../README.md#connect-to-aws) and use `uv run main.py --live`. The default demo simulates model responses.

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
