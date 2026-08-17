# Workflow

## Mode Selection

Use the smallest mode that fulfills the request.

| Mode | Required inputs | Primary output |
| --- | --- | --- |
| Diagnose | LaTeX root or template | Read-only project diagnosis and next action |
| Ingest | Paper, experiment, figure, or bibliography | Source record, maturity, reuse, and evidence status |
| Architecture | Source records and target degree structure | Thesis line, chapter map, claim-to-evidence map |
| Draft | Approved chapter scope and evidence | Patch or staged chapter draft |
| Revise | Text plus deadline/resources | Cost-ranked revision plan |
| Simulate review | Chapter or thesis plus evidence | Labeled simulated review report |
| Deliver | Built project and delivery manifest | Verified package or explicit blockers |
| Checkpoint/restore | Approved project scope | Local snapshot or staged recovery preview |

## Project Initialization

Do not initialize automatically. After confirmation, create sibling directories:

```text
<thesis-root>/
<thesis-name>.thesis-work/
<thesis-name>.thesis-backups/
```

Keep work and backup directories out of LaTeX includes, submission archives, cloud-sync folders, and shared temporary locations.

Store `thesis-state.yaml`, the claim ledger, the term glossary, simulated review reports, and other internal records under `<thesis-name>.thesis-work/`. Use `sources/` for source evidence cards, `experiments/` for experiment decision reports, and `defense/` for defense evidence matrices. Do not place them in the thesis source tree or delivery package.

If, and only if, the user confirms that language generation or dialogue is a core research subject, copy the hygiene policy into the work directory and declare `language_generation_or_dialogue`. Do not infer this context from a title, a cited model, or an isolated chapter. Keep the declaration empty for every other project.

## Material Ingestion

For every candidate paper, result, figure, or code artifact, record:

- Stable identifier and version date.
- Maturity: published, accepted, submitted, preprint, complete, preliminary, or unverified.
- Contribution and author-role information supplied by the user.
- Reuse status: usable, rewrite required, citation only, pending, or prohibited.
- Claims supported, evidence strength, limitations, and conflicts.

Create a source evidence card before promoting material into a thesis claim; record `source_id:version_id`, candidate `claim_id`, allowed wording, citation-integrity status, and falsification or weakening conditions. For an experiment that supports a claim, create an experiment decision report with its `experiment_id`, related `claim_id`, and `source_version`. Keep detailed evidence in these work-directory records and use their identifiers or paths in the ledger rather than duplicating facts.

When a citation is needed, follow `citation-integrity.md`; unresolved items remain visible as `manual_pending` or `blocked`. When versions conflict, mark the claim `pending_resolution`. Do not choose the most favorable value. Register incomplete candidate evidence as `preliminary` in `thesis-state.yaml`.

## Thesis Architecture

Build a single research line before drafting chapters:

1. State the engineering problem and constraints.
2. Map subproblems to methods, evidence, and chapters.
3. Identify dependencies between papers instead of listing papers chronologically.
4. Mark gaps as blocking, explainable boundary, appendix candidate, or optional enhancement.
5. Distinguish the degree contribution from individual paper contributions.

## Defense Preparation

After the innovation summary and its claim traces are available, create a defense evidence matrix in `<thesis-name>.thesis-work/defense/`. Map each anticipated question through `I-xxx` to existing `claim_id`, `experiment_id`, and a thesis location. Preserve the claim's allowed wording, evidence conditions, and falsification boundary; a matrix entry needing stronger evidence remains a preparation gap, not a stronger answer.

## Controlled Change

Use this order for every change:

1. Obtain a single approval for the exact files, protected files, and contiguous change batch.
2. Create a pre-change checkpoint after confirmation.
3. Produce a patch or write only approved files.
4. Run relevant validation.
5. Create a post-change checkpoint only when validation succeeds.
6. Report changed files, validation result, unresolved risk, and rollback checkpoint.
