# evalkit

`evalkit` is a small, config-driven evaluation harness for LLM applications.

The goal is simple: make it easy to define a set of test cases, run them against an LLM, score the outputs, and save results that are easy to inspect or share.

This is a Month-1 MVP. It is intentionally lightweight, but structured like an infrastructure project that can grow.

## What this project does

- Loads evaluation test cases from JSONL or CSV
- Reads evaluation settings from a YAML config
- Calls an LLM provider through a clean client interface
- Scores model outputs with pluggable metrics
- Writes per-case results, a summary file, and a Markdown report
- Supports dry runs so configs and datasets can be validated without API calls

## Why this exists

LLM behavior changes as prompts, models, tools, and context change. `evalkit` gives you a repeatable way to check whether a system is still behaving the way you expect.

Instead of relying on manual spot checks, you can keep test cases in version control and run the same eval whenever the system changes.

## How it works

```mermaid
flowchart LR
    A["YAML config"] --> B["Runner"]
    C["JSONL / CSV test cases"] --> B
    B --> D["Model client"]
    B --> E["Metric registry"]
    B --> F["JSONL, JSON, Markdown outputs"]
```

## Quickstart

```bash
poetry install
poetry run evalkit validate-config examples/configs/instruction_following.yml
poetry run evalkit run examples/configs/instruction_following.yml --dry-run
```

For a live OpenAI run:

```bash
export OPENAI_API_KEY=your_api_key_here
poetry run evalkit run examples/configs/instruction_following.yml
```

## Example config

```yaml
name: instruction_following
provider: openai
model: gpt-4.1-mini
metrics:
  - exact_match
  - similarity
  - length_deviation
testcases_path: examples/data/instruction_following.jsonl
output_dir: outputs/instruction_following
extra_params:
  temperature: 0.2
  max_tokens: 256
```

## Example test case

```json
{"id":"yes-no-1","input":"Answer only yes or no: Is water wet?","expected_output":"yes","metadata":{"category":"yes_no"}}
```

## Outputs

Each run writes:

- `results.jsonl`: one scored record per test case
- `summary.json`: aggregate metrics and run metadata
- `report.md`: a readable report for quick review

## Current metrics

- `exact_match`: normalized string match
- `similarity`: Levenshtein similarity from 0.0 to 1.0
- `length_deviation`: simple length-based format and verbosity proxy

## Project status

This MVP runs evaluations sequentially and includes one live provider client: OpenAI. The next useful additions are model comparison, latency/token/cost tracking, RAG-specific evals, and richer reporting.
