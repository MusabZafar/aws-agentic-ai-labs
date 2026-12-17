"""Evaluate a tool-selecting agent on a versioned set of labeled cases."""

import json
import re
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

from labkit.cli import run
from labkit.model import Model, parser, show

CASES = Path(__file__).with_name("cases.json")
TOOLS = {"stock": {"A100": "12", "B200": "0"}, "delivery": {"ORD-42": "in transit"}}


class Plan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: Literal["stock", "delivery", "none"]
    key: str


def predict(model, question):
    match = re.search(r"\b(ORD-\d+|[A-Z]\d{3})\b", question.upper())
    key = match[0] if match else ""
    tool = ("delivery" if key.startswith("ORD-") else "stock") if key else "none"
    plan = model.structured(
        Plan,
        "Choose stock for SKU A123 style identifiers, delivery for "
        "ORD-42 style order IDs. Copy the identifier to key. Use none and empty key for missing "
        "identifiers or unsupported questions. Question: " + question,
        {"tool": tool, "key": key},
    )
    answer = "unsupported" if plan.tool == "none" else TOOLS[plan.tool].get(plan.key, "unknown")
    return {"tool": plan.tool, "answer": answer}


def evaluate(model, cases):
    if not isinstance(cases, list) or len(cases) > 100:
        raise ValueError("Provide a list of at most 100 evaluation cases.")
    for case in cases:
        if not isinstance(case, dict) or any(
            not isinstance(case.get(field), str) or not case[field].strip()
            for field in ("id", "question", "expected_tool", "expected_answer")
        ):
            raise ValueError("Each case needs an ID, question, expected_tool and expected_answer.")
    if not cases or len({c["id"] for c in cases}) != len(cases):
        raise ValueError("Provide cases with unique IDs")
    rows = []
    for case in cases:
        actual = predict(model, case["question"])
        checks = {k: case["expected_" + k] == actual[k] for k in ("tool", "answer")}
        rows.append(
            {"id": case["id"], "actual": actual, "checks": checks, "passed": all(checks.values())}
        )
    scores = {k: sum(row["checks"][k] for row in rows) / len(rows) for k in ("tool", "answer")}
    return {
        "accuracy": scores,
        "pass_rate": sum(row["passed"] for row in rows) / len(rows),
        "cases": rows,
    }


def main() -> None:
    cli = parser(__doc__)
    cli.add_argument("--cases", type=Path, default=CASES)
    cli.add_argument("--threshold", type=float, default=1.0)
    args = cli.parse_args()
    if not 0 <= args.threshold <= 1:
        cli.error("threshold must be between 0 and 1")
    model = Model(args.live)
    result = evaluate(model, json.loads(args.cases.read_text(encoding="utf-8")))
    show({"mode": model.mode, **result})
    if result["pass_rate"] < args.threshold:
        raise SystemExit(1)


if __name__ == "__main__":
    run(main)
