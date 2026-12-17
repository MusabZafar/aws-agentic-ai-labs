"""Compare naive prompting with selective context and an exact-response cache."""

from decimal import Decimal

from labkit.cli import run
from labkit.model import Model, parser, show

POLICY = [
    "Backups are kept for 35 days.",
    "Teams submit access requests to their manager before the first day of a project.",
    "Keys are rotated every 60 days.",
    "The team reviews the service dashboard at the beginning of each work day.",
]
WORKLOAD = [("Backups", "35"), ("Keys", "60"), ("Backups", "35")]


def benchmark(model, optimized, price_in, price_out):
    cache = {}
    inputs = outputs = correct = hits = 0
    answers = []
    for topic, expected in WORKLOAD:
        facts = [p for p in POLICY if p.startswith(topic)] if optimized else POLICY
        prompt = "Return the number of days only. Topic: " + topic + "\n" + "\n".join(facts)
        limit = 16 if optimized else 128
        key = (model.id, prompt, limit)
        if optimized and key in cache:
            hits += 1
            answer = cache[key]
        else:
            example = next(p for p in facts if p.startswith(topic))
            demo = next(word for word in example.split() if word.isdigit())
            reply = model.ask(prompt, limit=limit, demo=demo, allow_partial=True)
            inputs += reply.input_tokens
            outputs += reply.output_tokens
            answer = reply.text
            if optimized and reply.stop == "end_turn":
                cache[key] = answer
        answers.append(answer)
        correct += answer == expected
    return {
        "requests": len(WORKLOAD),
        "model_calls": len(WORKLOAD) - hits,
        "cache_hits": hits,
        "input_tokens": inputs,
        "output_tokens": outputs,
        "correct": correct,
        "answers": answers,
        "estimated_usd": (inputs * price_in + outputs * price_out) / Decimal(1_000_000),
    }


def compare(model, price_in, price_out):
    if any(not p.is_finite() or p < 0 for p in (price_in, price_out)):
        raise ValueError("Prices must be finite and nonnegative")
    base = benchmark(model, False, price_in, price_out)
    optimized = benchmark(model, True, price_in, price_out)
    return {
        "usd_per_million": {"input": price_in, "output": price_out},
        "baseline": base,
        "optimized": optimized,
        "estimated_savings_usd": base["estimated_usd"] - optimized["estimated_usd"],
        "quality_preserved": optimized["correct"] >= base["correct"],
    }


def main() -> None:
    cli = parser(__doc__)
    cli.add_argument("--input-rate", type=Decimal, default=Decimal(1))
    cli.add_argument("--output-rate", type=Decimal, default=Decimal(4))
    args = cli.parse_args()
    model = Model(args.live)
    show(
        {
            "mode": model.mode,
            "pricing": "Illustrative defaults. Supply your own USD per million token rates.",
            **compare(model, args.input_rate, args.output_rate),
        }
    )


if __name__ == "__main__":
    run(main)
