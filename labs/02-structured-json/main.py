"""Extract a validated support ticket from a message."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from labkit.cli import run
from labkit.model import Model, parser, show

DEFAULT = "Checkout is unavailable to all customers. Contact Maya."


class Ticket(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    summary: str = Field(min_length=5, max_length=140)
    priority: Literal["low", "medium", "high"]
    contact: str | None


def extract(model, text):
    if not text.strip():
        raise ValueError("Message is empty")
    demo = {
        "summary": text.split(".")[0][:140],
        "priority": "high" if "unavailable" in text.lower() else "medium",
        "contact": text.partition("Contact ")[2].rstrip(".") or None,
    }
    return model.structured(
        Ticket,
        "Extract a support ticket. Outages are high priority. "
        "Use null for an unknown contact. Message: " + text,
        demo,
    )


def main() -> None:
    cli = parser(__doc__)
    cli.add_argument("--message", default=DEFAULT)
    args = cli.parse_args()
    model = Model(args.live)
    show({"mode": model.mode, "ticket": extract(model, args.message).model_dump()})


if __name__ == "__main__":
    run(main)
