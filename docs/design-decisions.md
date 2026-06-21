# Design Decisions

## Structured generation responses

Provider clients return `GenerationResponse` instead of plain strings. The runner can now treat text, latency, token usage, estimated cost, and safe provider metadata as one structured contract.

## Config-driven cost estimates

Pricing changes frequently, so `evalkit` does not hardcode provider rates. Cost is calculated only when pricing values are supplied in config, and reports label it as an estimate.

## Native provider clients

OpenAI, Anthropic, Gemini, and Ollama use their native API shapes. This keeps provider-specific behavior isolated and makes the abstraction honest instead of hiding differences behind an compatibility layer.

## Metric registry

The runner resolves metrics by name through a registry. This keeps YAML configs stable and prevents the runner from importing metric implementations directly.

## Deterministic RAG proxies

The RAG metrics are simple lexical checks. They are not semantic faithfulness measures, but they are deterministic, cheap, and useful for early regression tests.

## Dry-run mode

Dry runs validate config, testcase loading, metric names, multi-target resolution, output writing, and report rendering without secrets or provider availability.

## Deferred concurrency

`max_concurrency` remains in config because it belongs in the future product surface. The MVP stays sequential to keep ordering deterministic and failure modes easy to reason about.
