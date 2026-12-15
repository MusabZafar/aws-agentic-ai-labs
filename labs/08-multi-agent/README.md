# Lab 08 · Multi-agent orchestration

**Advanced** · Combine two reviewers’ decisions.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/08-multi-agent`, try the following in PowerShell.

```powershell
uv run main.py
uv run main.py --brief "tests passed, rollback tested, support staffed"
```

Two concurrent model calls review the same brief from different roles. The coordinator holds the release if either reviewer requests a hold. A third model call summarizes the reports. The decision field stays under program control.

Compare the initial support veto with the second run's ready decision. In demo mode the exact comma-separated phrases `rollback tested` and `support staffed` trigger readiness. Live reviewers can disagree. Remove one assurance and inspect the reasons. Nothing is released by this workflow.

## Verify

```powershell
uv run pytest -q test_lab.py
```

For a billable Bedrock run, [configure AWS](../../README.md#connect-to-aws) and use `uv run main.py --live`. The default demo simulates model responses.

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
