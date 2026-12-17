"""Trace one agent turn, exposing timings and token counts without prompt content."""

import json
from pathlib import Path

from botocore.exceptions import BotoCoreError, ClientError
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import Status, StatusCode

from labkit.cli import run
from labkit.model import Model, parser, show

CATALOG = {"search": "Search is operational.", "checkout": "Checkout is in maintenance."}


def trace(model, service):
    provider = TracerProvider()
    exporter = InMemorySpanExporter()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    tracer = provider.get_tracer("lab13")
    safe = {"record_exception": False, "set_status_on_exception": False}
    answer = None
    with tracer.start_as_current_span("agent.turn", **safe) as root:
        root.set_attribute("lab.live", model.live)
        try:
            with tracer.start_as_current_span("tool.lookup", **safe) as lookup:
                fact = CATALOG.get(service)
                if not fact:
                    lookup.set_status(Status(StatusCode.ERROR, "unknown service"))
                    raise ValueError("unknown service")
            with tracer.start_as_current_span("chat", **safe) as chat:
                chat.set_attribute("gen_ai.request.model", model.id if model.live else "demo")
                try:
                    reply = model.ask("Explain this status briefly: " + fact, demo=fact)
                except Exception as exc:
                    chat.set_status(Status(StatusCode.ERROR, type(exc).__name__))
                    raise
                chat.set_attribute("gen_ai.usage.input_tokens", reply.input_tokens)
                chat.set_attribute("gen_ai.usage.output_tokens", reply.output_tokens)
                answer = reply.text
        except (ValueError, BotoCoreError, ClientError) as exc:
            root.set_status(Status(StatusCode.ERROR, type(exc).__name__))
    spans = []
    for span in exporter.get_finished_spans():
        spans.append(
            {
                "name": span.name,
                "trace_id": f"{span.context.trace_id:032x}",
                "span_id": f"{span.context.span_id:016x}",
                "parent_id": f"{span.parent.span_id:016x}" if span.parent else None,
                "duration_ms": round((span.end_time - span.start_time) / 1e6, 3),
                "status": span.status.status_code.name,
                "error": span.status.description,
                "attributes": dict(span.attributes),
            }
        )
    provider.shutdown()
    return {"answer": answer, "spans": spans}


def main() -> None:
    cli = parser(__doc__)
    cli.add_argument("--service", default="search")
    cli.add_argument("--output", type=Path, help="Append trace spans as JSON Lines")
    args = cli.parse_args()
    model = Model(args.live)
    if model.live:
        _ = model.client
    result = trace(model, args.service)
    if args.output:
        with args.output.open("a", encoding="utf-8") as file:
            for span in result["spans"]:
                file.write(json.dumps(span) + "\n")
    show({"mode": model.mode, **result})
    if result["answer"] is None:
        raise SystemExit(1)


if __name__ == "__main__":
    run(main)
