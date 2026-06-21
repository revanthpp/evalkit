# evalkit

Multi-provider LLM benchmarking and evaluation.

`evalkit` is a lightweight, config-driven harness for running the same test suite across one or more LLM providers. It loads test cases, calls model clients, scores outputs, tracks latency/token/cost metadata, and writes reviewable artifacts.

## Why this matters

LLM evaluation becomes more valuable when teams can compare providers, track latency and cost, and detect regressions across the same test suite. `evalkit` keeps that workflow plain-file, reproducible, and easy to explain.

## Supported providers

- OpenAI
- Anthropic
- Gemini
- Ollama for local model benchmarking

## How it works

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

Dry runs do not require API keys or a running Ollama server.

## Model comparison

Use `targets` to benchmark multiple models with the same test cases and metrics:

```yaml
name: model_comparison_v1
metrics: [exact_match, similarity, length_deviation]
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
  - name: ollama_llama_local
    provider: ollama
    model: llama3.2
    extra_params:
      base_url: http://localhost:11434
```

Legacy single-model configs still work:

```yaml
provider: openai
model: gpt-4.1-mini
extra_params:
  temperature: 0.2
```

## Latency, tokens, and cost

Provider clients return a structured `GenerationResponse` with model output plus metadata. When providers return usage fields, `evalkit` records input tokens, output tokens, total tokens, and latency.

Cost is always an estimate. Pricing changes often, so `evalkit` does not hardcode provider pricing. It calculates cost only from pricing values supplied in your config.

## RAG evaluation scaffolding

RAG test cases can include:

- `contexts`
- `expected_contexts`
- `reference_answer`

The built-in RAG metrics are deterministic lexical proxies:

- `rag_context_contains_answer`
- `rag_answer_context_overlap`

They are useful for quick regression checks, not proof of semantic faithfulness.

## Output files

Each run writes:

- `results.jsonl`: one row per target and test case
- `summary.json`: serialized comparison summary
- `comparison.csv`: target-level metrics and metadata
- `report.md`: readable Markdown report

## Local models with Ollama

Ollama runs do not require an API key. By default, `evalkit` calls `http://localhost:11434`. Override with `OLLAMA_BASE_URL` or `extra_params.base_url`.

```bash
ollama pull llama3.2
poetry run evalkit run examples/configs/model_comparison.yml
```

## Validation

```bash
poetry run evalkit validate-config examples/configs/model_comparison.yml
poetry run evalkit validate-config examples/configs/model_comparison.yml --check-secrets
```

`--check-secrets` warns if required API key environment variables are missing. It does not require secrets during normal validation.
