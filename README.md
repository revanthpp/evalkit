# evalkit

**Multi-provider LLM benchmarking and evaluation for production-minded AI teams.**

[![CI](https://github.com/revanthpp/evalkit/actions/workflows/ci.yml/badge.svg)](https://github.com/revanthpp/evalkit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Poetry](https://img.shields.io/badge/packaging-poetry-informational)
![Status](https://img.shields.io/badge/status-MVP-brightgreen)

`evalkit` is a config-driven evaluation harness for LLM systems. It lets you run the same test suite across multiple providers, compare model quality, capture latency/token/cost metadata, and generate reviewable reports from plain YAML, JSONL, and CSV files.

It is intentionally small, but it is structured like infrastructure: typed configs, provider interfaces, metric registries, deterministic tests, and outputs that can grow into dashboards or CI regression gates.

## What Was Built

| Capability | What it does |
| --- | --- |
| Multi-provider benchmarking | Compare OpenAI, Anthropic, Gemini, and local Ollama models in one run. |
| Multi-model YAML configs | Define several `targets` and run the same dataset against each one. |
| Backward-compatible configs | Existing single-model `provider` and `model` configs still work. |
| Structured generation metadata | Provider clients return text plus latency, tokens, estimated cost, and safe raw metadata. |
| Config-driven cost estimates | Costs are calculated only from pricing values supplied in config. No stale hardcoded pricing. |
| RAG eval scaffolding | Test cases can include contexts, expected contexts, and reference answers. |
| Classic and RAG metrics | Includes exact match, similarity, length deviation, and two deterministic RAG proxy metrics. |
| Rich reports | Writes JSONL results, summary JSON, comparison CSV, and Markdown reports. |
| Dry-run workflow | Validate configs, test cases, metrics, outputs, and reports without API keys. |

## Why It Matters

LLM systems change whenever prompts, models, retrieval context, tools, or provider settings change. Manual spot checks do not scale. `evalkit` gives teams a repeatable way to ask:

- Did this model change improve quality?
- Which provider performs best on the same task suite?
- What latency and token usage tradeoffs are we making?
- Are RAG answers grounded in the retrieved context?
- Can this eval run safely in CI without real provider calls?

## Supported Providers

| Provider | Client | Secret |
| --- | --- | --- |
| OpenAI | Chat Completions API | `OPENAI_API_KEY` |
| Anthropic | Messages API | `ANTHROPIC_API_KEY` |
| Gemini | REST `generateContent` API | `GEMINI_API_KEY` |
| Ollama | Local HTTP API | None |

Ollama defaults to `http://localhost:11434` and can be overridden with `OLLAMA_BASE_URL` or `extra_params.base_url`.

## Architecture

```mermaid
flowchart TD
    A[YAML Config] --> B[EvalConfig]
    C[Test Cases JSONL/CSV] --> D[TestCase Loader]
    B --> E[Resolved Model Targets]
    D --> F[Eval Runner]
    E --> F
    F --> G[Provider Clients]
    G --> H[OpenAI]
    G --> I[Anthropic]
    G --> J[Gemini]
    G --> K[Ollama]
    F --> L[Metric Registry]
    L --> M[Classic Metrics]
    L --> N[RAG Metrics]
    F --> O[Results JSONL]
    F --> P[Summary JSON]
    F --> Q[Comparison CSV]
    F --> R[Markdown Report]
```

## Quickstart

```bash
poetry install
poetry run evalkit validate-config examples/configs/model_comparison.yml
poetry run evalkit run examples/configs/model_comparison.yml --dry-run
```

Dry runs do not call providers. They work without API keys and without a running Ollama server.

## Multi-Model Comparison

Use `targets` to benchmark multiple providers with the same test cases and metrics.

```yaml
name: model_comparison_v1
description: Benchmark the same instruction-following suite across multiple providers.

metrics:
  - exact_match
  - similarity
  - length_deviation

comparison_metric: similarity
testcases_path: examples/data/instruction_following.jsonl
output_dir: outputs/model_comparison

targets:
  - name: openai_gpt_4_1_mini
    provider: openai
    model: gpt-4.1-mini
    extra_params:
      temperature: 0.2
      max_tokens: 256
    pricing:
      input_per_1m_tokens: 0.0
      output_per_1m_tokens: 0.0

  - name: anthropic_claude_sonnet
    provider: anthropic
    model: claude-sonnet-4-5
    extra_params:
      temperature: 0.2
      max_tokens: 256

  - name: gemini_flash
    provider: gemini
    model: gemini-2.5-flash
    extra_params:
      temperature: 0.2
      max_output_tokens: 256

  - name: ollama_llama_local
    provider: ollama
    model: llama3.2
    extra_params:
      base_url: http://localhost:11434
```

Legacy single-target configs remain valid:

```yaml
name: instruction_following
provider: openai
model: gpt-4.1-mini
metrics: [exact_match, similarity, length_deviation]
testcases_path: examples/data/instruction_following.jsonl
output_dir: outputs/instruction_following
extra_params:
  temperature: 0.2
```

## Metrics

| Metric | Purpose |
| --- | --- |
| `exact_match` | Normalized exact string match. |
| `similarity` | Levenshtein similarity from `0.0` to `1.0`. |
| `length_deviation` | Simple format and verbosity proxy. |
| `rag_context_contains_answer` | Checks whether a gold answer appears in supplied context. |
| `rag_answer_context_overlap` | Lexical overlap between generated answer and context. |

The RAG metrics are deterministic proxies, not semantic faithfulness judges.

## RAG Evaluation Scaffolding

RAG test cases can include retrieval context and reference answers:

```json
{
  "id": "rag_001",
  "input": "According to the context, what is evalkit designed to do?",
  "expected_output": "evalkit is designed to run config-driven evaluations for LLM systems.",
  "reference_answer": "evalkit is designed to run config-driven evaluations for LLM systems.",
  "contexts": [
    "evalkit is a config-driven evaluation harness for LLM systems."
  ],
  "metadata": {
    "task": "rag"
  }
}
```

Run the included RAG example:

```bash
poetry run evalkit validate-config examples/configs/rag_basic.yml
poetry run evalkit run examples/configs/rag_basic.yml --dry-run
```

## Outputs

Every run writes a compact set of artifacts:

| File | Description |
| --- | --- |
| `results.jsonl` | One result per target and test case. |
| `summary.json` | Serialized comparison summary. |
| `comparison.csv` | Target-level metrics, latency, token usage, and estimated cost. |
| `report.md` | Human-readable model comparison report. |

Example:

```text
outputs/model_comparison/
├── results.jsonl
├── summary.json
├── comparison.csv
└── report.md
```

## Cost, Latency, And Tokens

Provider clients return a structured `GenerationResponse`:

```python
GenerationResponse(
    text="...",
    metadata=GenerationMetadata(
        provider="openai",
        model="gpt-4.1-mini",
        latency_ms=1234.5,
        input_tokens=100,
        output_tokens=40,
        total_tokens=140,
        estimated_cost=0.0001,
    ),
)
```

Cost values are estimates. `evalkit` does not hardcode provider pricing because pricing changes frequently. It only calculates cost from pricing values supplied in your config.

## Local Benchmarking With Ollama

```bash
ollama pull llama3.2
poetry run evalkit run examples/configs/model_comparison.yml
```

Ollama needs no API key. If your server runs somewhere else:

```bash
export OLLAMA_BASE_URL=http://localhost:11434
```

## Validation And Secrets

Normal validation does not require API keys:

```bash
poetry run evalkit validate-config examples/configs/model_comparison.yml
```

To check whether required provider secrets are present:

```bash
poetry run evalkit validate-config examples/configs/model_comparison.yml --check-secrets
```

Expected environment variables:

```bash
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
GEMINI_API_KEY=your_gemini_key_here
OLLAMA_BASE_URL=http://localhost:11434
```

`.env` is ignored by git.

## Development

```bash
poetry install
poetry run ruff check .
poetry run pytest
```

The test suite uses dummy clients and dry runs. It does not call real provider APIs.

## Current Limitations

- Runs are sequential; bounded async concurrency is intentionally deferred.
- RAG metrics are lexical checks, not full semantic faithfulness evaluation.
- Cost estimates depend on user-supplied pricing values.
- Live provider calls require user-managed credentials and provider availability.

## Roadmap

- Bounded async concurrency
- Provider retry and fallback policies
- Token and cost dashboards
- LLM-as-judge metrics
- Stronger RAG faithfulness metrics
- Dataset versioning
- Agent workflow tracing
- CI regression gates
