# Lab 10 · AI-powered infrastructure RCA

**Advanced** · Correlate a deployment with an error spike.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/10-infrastructure-rca`, try the following in PowerShell.

```powershell
uv run main.py
uv run main.py --events incident.json
```

Inspect the fictional [timeline](incident.json). The code sorts events, finds the highest error rate, and identifies the last deployment before it. The error rate goes from 0.2% to 12.4% and later falls to 0.3%. Review E2, E3 and E6 before accepting the connection-pool hypothesis.

The report also asks for an alternative explanation and a read-only follow-up. The code rejects citations to missing event IDs. Duplicate the sample and remove the deployment to see how the hypothesis changes. Use unique IDs, ISO timestamps, at least two metric events with numeric `error_pct`, and `detail` for log and change events. Live mode sends the supplied timeline to Bedrock. There is no connection to infrastructure or automatic remediation.

Supply at most 100 events with timezone-aware timestamps. Supported kinds are `metric`, `deploy`, `rollback` and `log`. The parser discards unrelated fields before generating the report.

## Verify

```powershell
uv run pytest -q test_lab.py
```

For a billable Bedrock run, [configure AWS](../../README.md#connect-to-aws) and use `uv run main.py --live`. The default demo simulates model responses.

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
