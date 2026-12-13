"""Answer a question with page references from a text PDF."""

import re
from pathlib import Path

from pypdf import PdfReader

from labkit.cli import run
from labkit.evidence import grounded, rank
from labkit.model import Model, parser, show

SAMPLE = Path(__file__).with_name("handbook.pdf")


def passages(path):
    if path.stat().st_size > 10 * 1024 * 1024:
        raise ValueError("Select a PDF of at most 10 MiB.")
    reader = PdfReader(path)
    if reader.is_encrypted or len(reader.pages) > 200:
        raise ValueError("Select an unencrypted PDF with at most 200 pages.")
    chunks = {}
    for number, page in enumerate(reader.pages, 1):
        words = re.findall(r"\S+\s*", page.extract_text() or "")
        for start in range(0, len(words), 200):
            if len(chunks) >= 200:
                raise ValueError("Split this PDF into smaller documents (200 passages maximum).")
            chunks[f"page {number}, passage {start // 200 + 1}"] = "".join(
                words[start : start + 220]
            )
    if not chunks:
        raise ValueError("No readable text. Run OCR on scanned pages first.")
    return chunks


def answer(model, path, question):
    chunks = passages(path)
    return grounded(model, question, chunks, rank(question, chunks))


def main() -> None:
    cli = parser(__doc__)
    cli.add_argument("--pdf", type=Path, default=SAMPLE)
    cli.add_argument("--question", default="How long are backups retained?")
    args = cli.parse_args()
    model = Model(args.live)
    show(
        {
            "mode": model.mode,
            "file": args.pdf.name,
            **answer(model, args.pdf, args.question).model_dump(),
        }
    )


if __name__ == "__main__":
    run(main)
