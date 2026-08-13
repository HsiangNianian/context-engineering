# Roadmap

The roadmap is organized around evidence, not feature count. Each milestone
should leave behind a runnable example, a falsifiable claim, and a reproducible
evaluation surface for learners and researchers.

## 0.1 — Inspectable assembly

- [x] Provenance-aware context items and bundles
- [x] Deterministic deduplication and ranking
- [x] Required-item and token-budget enforcement
- [x] JSON CLI and OpenAI Responses API adapter
- [x] Offline unit tests

## 0.2 — Measured context quality

- [ ] Exact, model-specific token counters
- [ ] Freshness and trust policies
- [ ] Conflict detection and source diversity constraints
- [ ] Golden evaluation datasets and quality/cost baselines

## 0.3 — Pluggable context sources

- [ ] Retriever protocol without embedding a retrieval backend
- [ ] Memory and repository adapters
- [ ] Redaction and policy hooks
- [ ] Bundle serialization with schema versioning

## Later research

- [ ] Learned ranking compared with explicit policies
- [ ] Compression with faithfulness measurements
- [ ] Cross-turn context lifecycle and forgetting policies

Milestones and issues in GitHub are the execution record; this file describes
the intended sequence and will change as evidence accumulates.
