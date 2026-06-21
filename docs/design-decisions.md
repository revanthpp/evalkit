# Design Decisions

## Config-driven evals

Eval definitions live in YAML so a run can be reviewed, versioned, and repeated without changing Python code. Unknown fields are ignored to keep room for future schema growth.

## CLI first

A CLI is easy to run locally, automate in CI, and wire into later orchestration. The project starts with Typer because it keeps commands typed and readable without much ceremony.

## Model provider abstraction

`BaseLLMClient` keeps provider-specific HTTP details out of the runner. New providers should add a client and update `build_client`, not spread conditional logic across the codebase.

## Metric registry

The runner asks the registry for metrics by name. This makes configs stable, metric discovery explicit, and future plugin-like metric loading straightforward.

## Structured outputs

The project writes JSONL for per-case analysis, JSON for summaries, and Markdown for human review. This keeps the MVP useful before any dashboard exists.

## No concurrency in Month 1

`max_concurrency` is part of the config because it is clearly part of the product surface, but Month 1 stays sequential to keep failures, rate limits, and output ordering simple.

## Known limitations

- Reference metrics do not capture semantic correctness well.
- There is no provider retry policy yet.
- Live runs only support OpenAI.
- No token, cost, or latency telemetry is captured.
- Reports are intentionally static files.
