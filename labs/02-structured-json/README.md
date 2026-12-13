# Lab 02 · Structured JSON generation

**Beginner** · Validate a support ticket and retry malformed JSON.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/02-structured-json`, try the following in PowerShell.

```powershell
uv run main.py
uv run main.py --message "Reports are delayed."
```

Compare the high-priority outage assigned to Maya with the second ticket's null contact. Inspect `Ticket` for the allowed priorities, summary size and extra-field rejection.

The client sends the JSON Schema as an instruction and validates the response with Pydantic. On a validation error, it shows the model the rejected answer and validation feedback once. Run the retry test to inspect this path. A second invalid answer raises a validation error.

## Verify

```powershell
uv run pytest -q test_lab.py
```

For a billable Bedrock run, [configure AWS](../../README.md#connect-to-aws) and use `uv run main.py --live`. The default demo simulates model responses.

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
