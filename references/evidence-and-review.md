# Evidence and Review

## Claim Ledger

Each core claim needs an identifier, chapter, maximum allowed wording, active source version, evidence strength, and conflict status.

Use these evidence strengths:

- `theory_verified`: derivation and stated assumptions are available.
- `experiment_verified`: configuration and result source are available.
- `literature_supported`: a primary source supports the factual statement.
- `preliminary`: useful for planning but not a final thesis conclusion.
- `unverified`: do not use for a core contribution.

Do not use a claim with `pending_resolution` or `unverified` as a thesis conclusion.

## Evidence Intake and Promotion

Use a source evidence card for material that may support a thesis claim and an experiment decision report for an experiment that may upgrade one. Keep the cards in `<thesis-name>.thesis-work/sources/` and reports in `<thesis-name>.thesis-work/experiments/`; their `source_id:version_id`, `experiment_id`, and `claim_id` must match the state ledger.

- A candidate conclusion with incomplete source identity, conditions, results, citation support, reproducibility information, or conflict resolution must be entered as `preliminary`. It may guide early drafting, but it cannot become an innovation point, core conclusion, delivery-ready claim, or a stronger defense answer.
- Promote a claim only when its supporting source or experiment records the available evidence, allowed wording, limitations, conflicts, and the conditions that would falsify or weaken it. Citation-dependent claims also require the metadata and claim-support checks in `citation-integrity.md`.
- For experimental claims, report the comparison unit, relevant complete results, baseline comparability, missing or failed runs, and appropriate uncertainty evidence. Do not infer a strong result from a best value or isolated p value. When formal significance testing does not apply, state why and narrow the conclusion to the available verification.
- Missing repeated runs or seeds, analysis unit, baseline comparability, raw metric, or uncertainty evidence is a blocker for an `experiment_verified` promotion unless the report documents why the item is not applicable and what narrower evidence remains.
- Run `validate_thesis_state.py --strict` at the existing core-conclusion and delivery gates. Its rejection of `preliminary`, `unverified`, or conflicting claims is the required control; do not override it with prose.

## Innovation Points

Treat the innovation summary in the claim ledger as the factual source for thesis-level innovation points. An innovation point must map to at least one core claim with `theory_verified` or `experiment_verified` evidence and `clear` conflict status.

- Trace the claim's `active_source_version` to its source record before accepting an innovation point. The active source must not be `pending`, `prohibited`, or `citation_only`; `reuse_status` is a source field, never a claim field.
- A `rewrite_required` source may support an innovation point when a documented deep-rewrite record exists and the thesis does not reuse unapproved wording, figures, or other material. This status is normal for published-paper source material and does not invalidate its verified result.
- Keep each innovation point's identifier, technical object, key values, applicable conditions, boundary, and conclusion direction aligned across the Chinese abstract, introduction, and conclusion. Adapt prose to the role and available space instead of copying it mechanically. Also check degree-application materials when the user provides or requests them. Keep the English abstract's terminology, values, and claims aligned with the Chinese abstract.
- Use three to five points as a common default only. Follow the school, department, or user template when it specifies another number.
- Challenge every point from the peer-review perspective: identify the technical distinction from prior work, the evidence supporting it, and its boundary. A point without a defensible answer is not ready for the thesis-level contribution list.
- Do not include `preliminary` or `unverified` claims. Obtain stronger evidence before upgrading them. Perform this check when innovation points enter the core-conclusion stage and before the relevant strict validation decision.

Example: an innovation row tied to `C-001` is acceptable only after the row traces `C-001` to its active source, records the source reuse status and rewrite location where required, and identifies the corresponding abstract, introduction, and conclusion statements. A claim without that trace remains a candidate rather than an innovation point.

## Engineering Review

### Communications and Signal Processing

Check system model, channel and noise assumptions, parameter consistency, convergence, complexity, delay, resource cost, scenario coverage, and baseline fairness.

### Computer Systems

Check workload, environment, implementation version, configuration parity, throughput, tail latency, resource use, scale, failure conditions, and reproducibility path.

### Intelligent Algorithms

Check data leakage, splits, preprocessing, randomness, hyperparameter budget, compute parity, baselines, ablations, robustness, generalization, and statistical support.

## Revision Decision

Classify each item as blocking, important, suggested, or optional. For each, show evidence, impact, minimum revision, cost, expected gain, dependency, and stop condition.

Never label an evidence failure as resolved solely because prose became more cautious. Narrowing a conclusion is valid only when the narrower claim is fully supported.

## Simulated Review Output

Begin every advisor, peer, or blind-review style report with the simulation disclaimer required by `SKILL.md`. Include strengths before issues and do not represent simulated feedback as an external decision.

For peer and language review, include citation-integrity findings: unresolved metadata, unsupported citation uses, and their effect on dependent claims. For defense review, use the defense evidence matrix to test whether a likely question has a traceable claim, evidence location, boundary, and honest preparation state.
