# Context Engineering

Context Engineering is the practice of deciding what an agent sees, remembers,
retrieves, and forgets at each decision point.

This repository is a small, inspectable Python prototype for one part of that
practice: assembling provenance-aware context under a token budget. It turns a
set of candidate `ContextItem` objects into an auditable `ContextBundle`, then
optionally sends that bundle to the OpenAI Responses API.

> **Status:** experimental foundation. The assembly algorithm is deterministic
> and tested; it is not yet a production retrieval or memory system.

## Scope

The current prototype provides:

- typed context items with kind, relevance, priority, required status, and provenance;
- deterministic normalization, deduplication, ranking, and budget selection;
- explicit failure when required context cannot fit;
- an audit trail explaining duplicate and budget exclusions;
- a JSON CLI for inspecting assembly without an API call;
- an optional OpenAI Responses API adapter configured from `.env`;
- offline tests for selection, validation, CLI output, and the API boundary.

The token estimator is intentionally simple and deterministic. Callers can set
`estimated_tokens` using the tokenizer for their target model when accurate
accounting is required.

## Non-goals

This repository does not currently provide:

- a vector database, search engine, or document ingestion platform;
- a general-purpose memory product;
- autonomous tool execution or retry policy;
- a single-agent control loop;
- multi-agent routing or workflow orchestration;
- self-modifying agent topology;
- automatic interpretation of ambiguous human goals.

Those concerns belong to adjacent engineering layers or future adapters. Keeping
them outside the core makes context decisions observable and testable.

## Boundary with the other engineering layers

| Layer | Primary question | Boundary of this repository |
| --- | --- | --- |
| Prompt Engineering | How should an instruction be expressed? | Consumes the assembled context; does not optimize prompt wording. |
| **Context Engineering** | What should the model know now? | Owns selection, provenance, ordering, budgets, and exclusion records. |
| Harness Engineering | What may the agent do, and in what runtime? | Supplies tools, permissions, isolation, recovery, and observability. |
| Loop Engineering | How does one agent act, verify, and stop? | Requests a bundle at a decision point; owns iteration and exit conditions. |
| Graph Engineering | How do multiple loops coordinate? | Passes scoped context between nodes; owns routing and shared workflow state. |
| Emergence Engineering | How may roles and topology adapt? | May change context demand; owns bounded structural adaptation. |
| Intent Engineering | What outcome, constraints, and evidence matter? | Provides policy inputs; owns goal clarification and acceptance criteria. |

## Quickstart

Prerequisites: [uv](https://docs.astral.sh/uv/) and Python 3.12 or newer.

```bash
uv sync --dev
uv run context-engineering assemble examples/context-items.json \
  --query "How is this project configured?" \
  --budget 32
```

The command prints a JSON `ContextBundle`, including selected items, their token
cost, remaining budget, and all exclusions. It does not make a network request.

To ask a model with that bundle:

```bash
cp .env.example .env
# Add your OPENAI_API_KEY to .env.
uv run context-engineering ask examples/context-items.json \
  --query "How is this project configured?" \
  --budget 32
```

The `ask` command uses `client.responses.create(...)` from `openai-python`. Never
commit `.env`; it is ignored by Git.

## Configuration

Configuration is loaded by `pydantic-settings` from environment variables and a
local `.env` file.

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| `OPENAI_API_KEY` | For `ask` only | none | Authenticates the OpenAI client. |
| `OPENAI_MODEL` | No | `gpt-5.6` | Selects the Responses API model. |
| `OPENAI_BASEURL` | No | OpenAI SDK default | Selects a custom OpenAI-compatible endpoint. |

`assemble` is fully offline and does not require any of these variables. The
base URL variable intentionally uses the exact spelling `OPENAI_BASEURL`. When
it is omitted or blank, the client does not pass a `base_url` override and
`openai-python` keeps its default endpoint. Custom endpoints commonly include a
trailing `/v1`; follow the selected provider's documented URL shape.

## Architecture

```text
JSON candidates
      │ validate
      ▼
ContextItem[] ── provenance, priority, relevance, required, token cost
      │ normalize + deduplicate + rank
      ▼
ContextAssembler ── enforce required set and token budget
      │
      ▼
ContextBundle ── selected items + exclusions + accounting
      ├──────────────► JSON inspection
      └──────────────► OpenAI Responses API (optional)
```

Selection is stable: required items sort first, followed by descending priority
and relevance, with item ID as a deterministic tie-breaker. Normalized duplicate
content keeps the highest-ranked candidate. Required items must fit collectively;
ordinary items are selected greedily when they fit the remaining budget.

The current budget counts item content, not prompt wrappers, the query, or model
output. That explicit limitation is tracked in the roadmap.

## Repository tree

```text
.
├── docs/
│   ├── concepts/README.md       # Domain vocabulary and future concept notes
│   └── roadmap/README.md        # Evidence-oriented release roadmap
├── examples/
│   ├── README.md
│   └── context-items.json       # Runnable CLI input
├── experiments/
│   ├── README.md
│   └── evals/README.md          # Future datasets, scorers, and baselines
├── src/context_engineering/
│   ├── __init__.py              # Public domain API
│   ├── __main__.py              # python -m entry point
│   ├── assembler.py             # Selection policy and budget enforcement
│   ├── cli.py                   # assemble and ask commands
│   ├── llm.py                   # OpenAI Responses API boundary
│   ├── models.py                # Context, provenance, and audit models
│   └── settings.py              # .env-backed configuration
├── tests/                       # Offline behavior and boundary tests
├── .env.example
├── LICENSE
├── pyproject.toml
└── uv.lock
```

The documentation and experiment directories are deliberate roadmap surfaces,
not claims that those capabilities already exist.

## Development

```bash
uv sync --dev
uv run ruff format .
uv run ruff check .
uv run pytest
```

Keep assembly policies deterministic and cover behavioral changes with tests.
API tests must use fakes; the test suite must not require credentials or network
access.

## Roadmap

The immediate sequence is:

1. establish exact model-specific token accounting;
2. add freshness, trust, conflict, and diversity policies;
3. measure answer quality and context cost on versioned evaluation fixtures;
4. define narrow source-adapter and policy-hook protocols;
5. investigate compression and cross-turn forgetting only after baselines exist.

See [`docs/roadmap/README.md`](docs/roadmap/README.md) for milestones and explicit
non-claims, and [`docs/concepts/README.md`](docs/concepts/README.md) for the domain
vocabulary.

## License

MIT
