# Lab 03 · PDF question answering with citations

**Beginner** · Find and verify a quote on the right PDF page.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/03-pdf-qa`, try the following in PowerShell.

```powershell
uv run main.py
uv run main.py --question "Who approves access requests?"
uv run main.py --question "Restaurant menu?"
```

Open the [three-page handbook](handbook.pdf). Verify that the first answer quotes the 35-day policy on page 2. The next two runs demonstrate another page and an unsupported question.

The lab extracts text with pypdf and makes overlapping passages of up to 220 words on each page. It ranks word counts by cosine similarity and sends at most two passages to the answer step. The [citation check](../../labkit/evidence.py) verifies source IDs and normalized quote text. Read the excerpt to judge whether it supports the claim.

Use `--pdf "path/to/file.pdf"` with a small text PDF. Scans need OCR first. In live mode the question and selected passages go to Bedrock. Rebuild the optional fixture with `uv run --with reportlab make_sample.py`.

Use trusted, unencrypted documents up to 10 MiB, 200 pages and 200 passages. These limits do not sandbox the PDF parser.

## Verify

```powershell
uv run pytest -q test_lab.py
```

For a billable Bedrock run, [configure AWS](../../README.md#connect-to-aws) and use `uv run main.py --live`. The default demo simulates model responses.

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
