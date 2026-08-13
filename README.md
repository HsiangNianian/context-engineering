# Context Engineering

Context Engineering asks a practical question: **what should an agent know at
this decision point?** It covers selection, provenance, ordering, budgeting,
and deliberate forgetting—not prompt wording or workflow control.

This repository is a research and learning lab built around an executable
reference prototype. The code makes context decisions inspectable so ideas can
be run, tested, criticized, and replaced rather than left as diagrams.

> **Status:** experimental foundation. Deterministic assembly and its API
> boundary are tested. This is not yet a production retrieval or memory system,
> and no benchmark result is claimed.

## Who this is for

This repository serves two audiences that benefit from sharing the same small,
observable system:

- **Agent newcomers** who want to see how raw information becomes model input
  without starting from a large framework.
- **Frontier agent developers** who need a controlled surface for testing
  context policies, measurements, and failure modes.

It may also help evaluators and framework authors who need precise vocabulary
for context decisions. It is not a drop-in retrieval platform or a survey of
every memory architecture.

## Choose a path

### Learn

Begin with the [concept glossary](docs/concepts/README.md), then inspect
[`examples/context-items.json`](examples/context-items.json). Run `assemble`
and compare selected items, exclusions, and remaining budget.

Next, read `models.py`, `assembler.py`, and their tests in that order. This path
shows how provenance, ranking, required context, deduplication, and budget
failure become explicit domain behavior.

### Build

Use the typed models and deterministic assembler as reference components. Start
offline, preserve the exclusion audit, and replace the token estimate or policy
only when your application can test the new guarantee.

The OpenAI adapter demonstrates one boundary, not a mandatory architecture.
Keep retrieval, storage, orchestration, and permissions outside the assembly
core unless an experiment needs a narrow adapter.

### Research

Choose one [open research question](#open-research-questions), state a
falsifiable hypothesis, and add versioned fixtures under `experiments/evals/`.
Compare quality and cost against the deterministic baseline.

Record inputs, provenance, policy, model, token accounting, latency, and known
limitations. A result belongs here when another person can reproduce it or
explain why they cannot.

## What the prototype does

The current executable prototype provides:

- typed context items with kind, relevance, priority, required status, and
  provenance;
- deterministic normalization, deduplication, ranking, and budget selection;
- explicit failure when required context cannot fit;
- an audit trail for duplicate and token-budget exclusions;
- an offline JSON CLI for inspecting assembly;
- an optional OpenAI Responses API adapter configured from `.env`;
- offline tests for selection, validation, CLI output, settings, and the API
  boundary.

Selection is stable. Required items sort first, followed by descending priority
and relevance, with item ID as the final tie-breaker. Normalized duplicate
content keeps the highest-ranked candidate.

The built-in token estimate uses four UTF-8 bytes per token. Callers may provide
`estimated_tokens` from a target tokenizer. The budget excludes prompt wrappers,
the query, and model output, so it must not be described as exact accounting.

## Scope and non-goals

This repository owns the transformation from candidate information to an
auditable context bundle. Its core concerns are selection, provenance, ordering,
budget use, exclusion, and the evidence needed to evaluate those decisions.

It does not currently provide:

- a vector database, search engine, or document ingestion platform;
- a general-purpose memory product;
- autonomous tool execution or retry policy;
- a single-agent control loop;
- multi-agent routing or workflow orchestration;
- self-modifying agent topology;
- automatic interpretation of ambiguous human goals.

Keeping these concerns outside the core makes context behavior easier to isolate,
measure, and challenge.

## Boundary with the other engineering layers

| Layer | Primary question | Boundary of this repository |
| --- | --- | --- |
| Prompt Engineering | How should an instruction be expressed? | Consumes the bundle; does not optimize wording. |
| **Context Engineering** | What should the model know now? | Owns selection, provenance, ordering, budgets, and exclusions. |
| Harness Engineering | What may the agent do, and in what runtime? | Supplies tools, permissions, isolation, recovery, and observability. |
| Loop Engineering | How does one agent act, verify, and stop? | Requests a bundle; owns iteration and exit conditions. |
| Graph Engineering | How do multiple loops coordinate? | Passes scoped context; owns routing and shared workflow state. |
| Emergence Engineering | How may roles and topology adapt? | May change context demand; owns bounded structural adaptation. |
| Intent Engineering | What outcome, constraints, and evidence matter? | Provides policy inputs; owns goals and acceptance criteria. |

## Quickstart

Prerequisites: [uv](https://docs.astral.sh/uv/) and Python 3.12 or newer.

```bash
uv sync --dev
uv run context-engineering assemble examples/context-items.json \
  --query "How is this project configured?" \
  --budget 32
```

The command prints a JSON `ContextBundle` with selected items, token use,
remaining budget, and exclusions. It makes no network request and needs no API
key.

To ask a model with the same bundle:

```bash
cp .env.example .env
# Add your OPENAI_API_KEY to .env.
uv run context-engineering ask examples/context-items.json \
  --query "How is this project configured?" \
  --budget 32
```

The `ask` command uses `client.responses.create(...)` from `openai-python`.
Never commit `.env`; it is ignored by Git.

## Configuration

`pydantic-settings` loads configuration from environment variables and a local
`.env` file.

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| `OPENAI_API_KEY` | For `ask` only | none | Authenticates the OpenAI client. |
| `OPENAI_MODEL` | No | `gpt-5.6` | Selects the Responses API model. |
| `OPENAI_BASEURL` | No | OpenAI SDK default | Selects a custom OpenAI-compatible endpoint. |

`assemble` is fully offline. `OPENAI_BASEURL` intentionally uses that exact
spelling. When it is omitted or blank, the client leaves `base_url` unset and
`openai-python` keeps its default endpoint.

Custom endpoints commonly include a trailing `/v1`. Follow the selected
provider's documented URL shape.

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

`ContextItem` is the candidate unit, `Provenance` records its origin, and
`ContextBundle` is the selected result plus its audit trail. `ContextAssembler`
is the replaceable policy boundary between them.

This separation lets a learner trace one complete decision while a researcher
can change ranking, accounting, or policy without hiding the comparison inside
a larger agent runtime.

## Open research questions

1. **Sufficiency and stopping:** How can an assembler detect that a bundle has
   enough evidence for a task, or that no bundle can support a reliable answer,
   before spending the full budget?

2. **Causal value and interaction:** How can we estimate an item's marginal
   value when two useful items reinforce, contradict, or distract from each
   other inside the model's context window?

3. **Freshness and forgetting:** When should recent context displace stable
   context, and how can a system prove that forgetting stale information improves
   decisions rather than erasing necessary history?

4. **Trust and conflict:** How should provenance, source independence, and
   conflicting claims affect selection without collapsing trust into one opaque
   score?

5. **Budget allocation:** How should a fixed context budget be divided among
   instructions, observations, retrieved evidence, and memory as the task and
   model change?

These questions require task-level evidence. A smaller bundle is not better by
itself, and a plausible model answer is not proof that the selected context was
sufficient.

## Repository tree

```text
.
├── docs/
│   ├── concepts/README.md       # Domain vocabulary and concept notes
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

The documentation and experiment directories are roadmap surfaces, not claims
that the planned capabilities already exist.

## Development

```bash
uv sync --dev
uv run ruff format .
uv run ruff check .
uv run pytest
uv build
```

Keep assembly policies deterministic and cover behavior changes with tests. API
tests must use fakes; the default suite must not require credentials or network
access.

Research artifacts should state a hypothesis, fixture version, configuration,
metric, result, and limitation. Do not promote exploratory results to project
claims until the evaluation is reproducible.

## Roadmap

The immediate sequence is:

1. establish exact model-specific token accounting;
2. add freshness, trust, conflict, and diversity policies;
3. measure answer quality and context cost on versioned evaluation fixtures;
4. define narrow source-adapter and policy-hook protocols;
5. investigate compression and cross-turn forgetting after baselines exist.

See the [roadmap](docs/roadmap/README.md) for milestones and explicit non-claims.
The [concept glossary](docs/concepts/README.md) defines the project's domain
language.

## License

MIT
