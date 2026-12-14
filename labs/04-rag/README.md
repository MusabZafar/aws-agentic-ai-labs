# Lab 04 · RAG with Amazon Bedrock

**Intermediate** · Embed, rank and cite Markdown passages.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/04-rag`, try the following in PowerShell.

```powershell
uv run main.py
uv run main.py --question "When are releases scheduled?" --top-k 1
```

The first result should rank `credentials.md#1` highest and quote the 60-day policy. Inspect [the corpus](docs/) and add a short Markdown file covering a different policy. Use `--docs` for another folder of UTF-8 Markdown files.

The index lives in memory. Each passage has up to 140 words with 20 words of overlap. Offline mode uses term counts. With `--live`, the query and every passage each make a [Titan Text Embeddings V2](https://docs.aws.amazon.com/bedrock/latest/userguide/model-parameters-titan-embed-text.html) request. Cosine similarity ranks the vectors. The generator receives the best passages and has to quote them. Compare the retrieval scores for two paraphrases. A positive score alone is weak evidence of relevance.

The lab accepts regular files up to 1 MiB each and at most 100 passages in total. It checks these limits before requesting embeddings.

## Verify

```powershell
uv run pytest -q test_lab.py
```

For a billable Bedrock run, [configure AWS](../../README.md#connect-to-aws) and use `uv run main.py --live`. The default demo simulates model responses.

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
