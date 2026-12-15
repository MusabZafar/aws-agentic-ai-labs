"""Parallel specialists review a release and a coordinator reconciles their advice."""

from concurrent.futures import ThreadPoolExecutor
from typing import Literal

from pydantic import BaseModel, Field

from labkit.cli import run
from labkit.model import Model, parser, show

ROLES = {
    "reliability": "Assess test coverage and rollback readiness.",
    "support": "Assess customer communication and staffing.",
}


class Review(BaseModel):
    verdict: Literal["ready", "hold"]
    reason: str = Field(min_length=1)


def coordinate(model, brief):
    if model.live:
        # Construct the SDK client before sharing it between worker threads.
        _ = model.client

    def review(role):
        required = {"reliability": "rollback tested", "support": "support staffed"}[role]
        ready = required in brief.lower().split(", ")
        return model.structured(
            Review,
            f"You are the {role} reviewer. {ROLES[role]} Hold if evidence is missing. Release: {brief}",
            {
                "verdict": "ready" if ready else "hold",
                "reason": ("Confirmed " if ready else "Need confirmation of ") + required,
            },
        ).model_dump()

    with ThreadPoolExecutor(max_workers=len(ROLES)) as pool:
        reviews = dict(zip(ROLES, pool.map(review, ROLES), strict=True))
    blocked = [role for role, r in reviews.items() if r["verdict"] == "hold"]
    decision = "hold" if blocked else "ready"
    summary = model.ask(
        f"Summarize next steps for this {decision} decision. Reports: {reviews}",
        system="You coordinate the release. Do not override the decision.",
        demo=" ".join(f"{role}: {review['reason']}." for role, review in reviews.items()),
    )
    return {"reviews": reviews, "decision": decision, "summary": summary.text}


def main() -> None:
    cli = parser(__doc__)
    cli.add_argument("--brief", default="tests passed, rollback tested, support pending")
    args = cli.parse_args()
    model = Model(args.live)
    show({"mode": model.mode, **coordinate(model, args.brief)})


if __name__ == "__main__":
    run(main)
