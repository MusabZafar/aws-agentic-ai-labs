# Lab 14 · AI agent evaluation

**Advanced** · Score tool routing and exact answers against labeled cases.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/14-evaluation`, try the following in PowerShell.

```powershell
uv run main.py
uv run main.py --cases cases.json --threshold 0.9
```

Each [test case](cases.json) supplies a question, expected tool and expected answer. The planner receives the question only. A local lookup executes the chosen plan. The report scores tool selection, exact answer matches and the fraction passing both checks.

All six demo cases should pass. Copy the file, change one expected answer and rerun with `--cases` pointing to the copy. A pass rate below the threshold gives exit code 1. Live mode calls Bedrock for each case. This tiny dataset demonstrates regression testing and cannot establish production quality.

The evaluator validates every case before its first model call. Split datasets larger than 100 cases into separate files.

## Verify

```powershell
uv run pytest -q test_lab.py
```

For a billable Bedrock run, [configure AWS](../../README.md#connect-to-aws) and use `uv run main.py --live`. The default demo simulates model responses.

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
