# Lab 06 · LangGraph with Amazon Bedrock

**Intermediate** · Route a request to a specialist node.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/06-langgraph`, try the following in PowerShell.

```powershell
uv run main.py
uv run main.py --request "The mobile app freezes at startup"
```

Watch the updates emitted by the compiled graph. The first node writes a queue name to the shared state. A conditional edge selects billing or technical support, and the chosen node writes the reply before the graph ends.

Check that each run visits exactly one specialist. The graph runs in both modes. With `--live`, classification and reply generation use separate Converse requests. Try adding a third queue to the schema, conditional targets and reply examples.

## Verify

```powershell
uv run pytest -q test_lab.py
```

For a billable Bedrock run, [configure AWS](../../README.md#connect-to-aws) and use `uv run main.py --live`. The default demo simulates model responses.

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
