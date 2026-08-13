# Concepts

This directory will hold stable definitions and design notes for the project's
domain language. The initial vocabulary is:

- **Context item**: a bounded piece of candidate information.
- **Provenance**: the source, location, capture time, and source-specific metadata.
- **Context bundle**: selected items plus budget accounting and exclusion records.
- **Assembly**: deterministic deduplication, ranking, and selection under a budget.
- **Required context**: an item whose absence invalidates a bundle.

Near-term concept notes will cover trust labels, freshness, conflict handling,
token accounting, and context quality evaluation.
