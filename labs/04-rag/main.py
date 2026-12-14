"""Embed a small local corpus, retrieve passages, and generate a grounded answer."""

import json
from pathlib import Path

from labkit.cli import run
from labkit.evidence import grounded, lexical_vectors, rank
from labkit.model import Model, parser, show

DATA = Path(__file__).with_name("docs")


def index(folder):
    chunks = {}
    for path in sorted(folder.glob("*.md")):
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 1024 * 1024:
            raise ValueError("Use regular Markdown files of up to 1 MiB each.")
        words = path.read_text(encoding="utf-8").split()
        for start in range(0, len(words), 120):
            if len(chunks) >= 100:
                raise ValueError("Split the corpus into smaller folders (100 passages maximum).")
            chunks[f"{path.name}#{start // 120 + 1}"] = " ".join(words[start : start + 140])
    return chunks


def titan(client, texts):
    vectors = []
    for text in texts:
        response = client.invoke_model(
            modelId="amazon.titan-embed-text-v2:0",
            contentType="application/json",
            accept="application/json",
            body=json.dumps({"inputText": text, "dimensions": 512, "normalize": True}),
        )
        with response["body"] as stream:
            vectors.append(json.loads(stream.read())["embedding"])
    return vectors


def search(model, folder, question, k):
    chunks = index(folder)
    embed = (lambda texts: titan(model.client, texts)) if model.live else lexical_vectors
    hits = rank(question, chunks, embed, k)
    return {
        "retrieved": [{"id": key, "cosine": round(score, 4)} for score, key in hits],
        **grounded(model, question, chunks, hits).model_dump(),
    }


def main() -> None:
    cli = parser(__doc__)
    cli.add_argument("--docs", type=Path, default=DATA)
    cli.add_argument("--question", default="When should we rotate service keys?")
    cli.add_argument("--top-k", type=int, choices=range(1, 6), default=2)
    args = cli.parse_args()
    model = Model(args.live)
    show({"mode": model.mode, **search(model, args.docs, args.question, args.top_k)})


if __name__ == "__main__":
    run(main)
