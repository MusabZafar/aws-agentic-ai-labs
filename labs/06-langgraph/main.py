"""Classify a support request and route it through LangGraph."""

from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

from labkit.cli import run
from labkit.model import Model, parser, show


class Route(BaseModel):
    queue: Literal["billing", "technical"]


class State(TypedDict, total=False):
    request: str
    queue: str
    reply: str


def workflow(model):
    def classify(state):
        request = state["request"]
        billing = any(word in request.lower() for word in ("invoice", "charge", "bill", "refund"))
        choice = model.structured(
            Route,
            "Choose a support queue for: " + request,
            {"queue": "billing" if billing else "technical"},
        )
        return {"queue": choice.queue}

    def respond(state):
        queue = state["queue"]
        demo = {
            "billing": "Please share the invoice reference, without any card details.",
            "technical": "Which version did you use and what error appeared?",
        }
        return {
            "reply": model.ask(
                state["request"],
                system=f"You handle {queue} support. Ask one clarifying question. Never request secrets.",
                demo=demo[queue],
            ).text
        }

    graph = StateGraph(State)
    graph.add_node("classify", classify)
    graph.add_edge(START, "classify")
    for queue in ("billing", "technical"):
        graph.add_node(queue, respond)
        graph.add_edge(queue, END)
    graph.add_conditional_edges("classify", lambda state: state["queue"], ["billing", "technical"])
    return graph.compile()


def main() -> None:
    cli = parser(__doc__)
    cli.add_argument("--request", default="I see a duplicate charge on my invoice.")
    args = cli.parse_args()
    model = Model(args.live)
    for event in workflow(model).stream({"request": args.request}, stream_mode="updates"):
        show({"mode": model.mode, "node": event})


if __name__ == "__main__":
    run(main)
