# Lab 11 · Agent memory and context management

**Advanced** · Recall preferences within a context budget.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/11-memory`, try the following in PowerShell.

```powershell
uv run main.py --user ana --remember "Prefer short answers" --question "Explain RAG"
uv run main.py --user ana
uv run main.py --user ben
uv run main.py --user ana --budget 35
uv run main.py --user ana --forget
```

Compare Ana's recall with Ben's empty history in a fresh database. A preference persists across sessions. The context builder reserves space for the current question and preference, then selects recent complete question-answer pairs until the estimated token budget fills. Check `prior_turns_used` after reducing the budget.

`--remember` replaces the saved preference. `--forget` deletes that user's rows. The plain-text database defaults to `.state/memory.sqlite`. Use `--db` to isolate experiments. User names partition data without authenticating anyone. The estimate is heuristic and the database retains older turns until cleared. Avoid private data, especially when switching from offline to live mode.

## Verify

```powershell
uv run pytest -q test_lab.py
```

For a billable Bedrock run, [configure AWS](../../README.md#connect-to-aws) and use `uv run main.py --live`. The default demo simulates model responses.

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
