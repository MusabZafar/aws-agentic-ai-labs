# Lab 15 · Token and cost optimization

**Advanced** · Compare token use, cost and accuracy.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/15-cost-optimization`, try the following in PowerShell.

```powershell
uv run main.py
uv run main.py --input-rate 0.50 --output-rate 2.00
```

Run the same three policy questions twice. The baseline sends all facts. The optimized pass selects the relevant fact, reduces the output limit and reuses an identical completed response. Expect three baseline calls and two optimized calls in demo mode. Compare answers and correctness before accepting savings.

Both rates are illustrative USD per million tokens. Supply applicable rates from [Bedrock pricing](https://aws.amazon.com/bedrock/pricing/) for the model and region. The estimate multiplies each token count by its rate and divides the sum by one million. It excludes other fees. Live mode uses reported usage and runs both variants. The in-memory cache lasts one benchmark. A shared cache would also need user isolation and invalidation when policies change.

## Verify

```powershell
uv run pytest -q test_lab.py
```

For a billable Bedrock run, [configure AWS](../../README.md#connect-to-aws) and use `uv run main.py --live`. The default demo simulates model responses.

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
