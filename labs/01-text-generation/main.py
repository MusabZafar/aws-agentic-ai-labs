"""Generate a short explanation with Bedrock Converse."""

from labkit.cli import run
from labkit.model import Model, parser, show

DEFAULT = "Explain retrieval augmented generation to a new developer in two sentences."


def generate(model, prompt, temperature, limit):
    if not prompt.strip() or not 0 <= temperature <= 1 or not 1 <= limit <= 4096:
        raise ValueError("Use a nonempty prompt, temperature 0..1 and max tokens 1..4096")
    demo = (
        "Retrieval finds passages relevant to a question. A language model then uses "
        "those passages to write an answer."
        if prompt == DEFAULT
        else f"Demo received: {prompt}. Use --live for generated text."
    )
    return model.ask(prompt, demo=demo, temperature=temperature, limit=limit, allow_partial=True)


def main() -> None:
    cli = parser(__doc__)
    cli.add_argument("--prompt", default=DEFAULT)
    cli.add_argument("--temperature", type=float, default=0.3)
    cli.add_argument("--max-tokens", type=int, default=180)
    args = cli.parse_args()
    model = Model(args.live)
    reply = generate(model, args.prompt, args.temperature, args.max_tokens)
    show({"mode": model.mode, **reply.report()})


if __name__ == "__main__":
    run(main)
