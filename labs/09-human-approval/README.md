# Lab 09 · Human-in-the-loop workflows

**Advanced** · Pause, inspect and approve a local draft.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/09-human-approval`, try the following in PowerShell.

```powershell
$draft = uv run main.py propose | ConvertFrom-Json
uv run main.py review $draft.id
uv run main.py outbox
```

The first command saves a pending request and captures its ID. Review the draft. If you accept it, run these commands.

```powershell
uv run main.py approve $draft.id
uv run main.py outbox
```

To decline a pending request use `uv run main.py reject $draft.id`. Only an approved request adds a row to the local outbox. A conditional update and the insert share one transaction. Try approving the same ID twice and confirm there is only one row.

The database defaults to `.state/approval.sqlite`. Pass the same `--db` on each step to isolate an exercise. Only `propose --live` invokes Bedrock. Nothing is sent externally from the outbox. This exercise assumes one trusted local reviewer and has no identity checks.

## Verify

```powershell
uv run pytest -q test_lab.py
```

For a billable Bedrock run, [configure AWS](../../README.md#connect-to-aws) and use `uv run main.py propose --live`. The default demo simulates model responses.

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
