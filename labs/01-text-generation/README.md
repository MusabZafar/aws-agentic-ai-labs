# Lab 01 · Amazon Bedrock text generation

**Beginner** · Control a Converse request and read its usage.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/01-text-generation`, try the following in PowerShell.

```powershell
uv run main.py
uv run main.py --prompt "Explain vector search" --temperature 0.1 --max-tokens 80
```

The first run returns a short explanation of retrieval, input and output token estimates, and an end-of-turn reason. Follow `generate` into [Model.ask](../../labkit/model.py) to see how a user message becomes a Converse request.

Try the second command with `--live` and then reduce the output limit to 10. Look for a changed stop reason. The demo echoes custom prompts and does not emulate sampling or truncation.

## Verify

```powershell
uv run pytest -q test_lab.py
```

For a billable Bedrock run, [configure AWS](../../README.md#connect-to-aws) and use `uv run main.py --live`. The default demo simulates model responses.

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
