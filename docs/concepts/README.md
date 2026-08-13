# Concepts

This glossary is the shortest conceptual route into the executable prototype.
Each term should map to a type, policy, output field, or test before it is treated
as part of the project's stable domain language.

The initial vocabulary is:

- **Context item**: a bounded piece of candidate information.
- **Provenance**: the source, location, capture time, and source-specific metadata.
- **Context bundle**: selected items plus budget accounting and exclusion records.
- **Assembly**: deterministic deduplication, ranking, and selection under a budget.
- **Required context**: an item whose absence invalidates a bundle.

Read these terms in data-flow order: candidates become items, provenance makes
their origin inspectable, assembly applies policy, and the bundle records both
selection and exclusion.

Near-term notes will cover trust labels, freshness, conflict handling, token
accounting, context sufficiency, and quality evaluation.
