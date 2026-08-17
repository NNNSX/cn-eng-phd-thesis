# Citation Integrity

Use this reference during material ingestion and peer or language review. It verifies citations; it does not search external services automatically, download papers, or edit BibTeX files.

## Two Verification Layers

### Metadata

Verify title, authors, year, version, DOI/arXiv identifier or publication information against an accessible authoritative record, then compare the result with the local bibliography entry. Record the checked source and any ambiguity. Do not complete missing fields from memory.

### Claim Support

For each factual statement, comparison, or conclusion that depends on a citation, confirm that the cited material supports that exact use. Record a page, section, table, figure, theorem, or another stable location together with the supported wording and boundary. A citation that merely concerns the same topic does not necessarily support the thesis claim.

## Status and Escalation

Use `verified` when both the required metadata and the relevant claim support have been checked. Use `manual_pending` when access, identity, version, or claim support still requires human confirmation. Use `blocked` when the available material contradicts the proposed use or cannot safely identify the source.

- List every unresolved citation in the simulated review or delivery report as pending; do not silently pass, delete, or guess it.
- A core claim whose necessary citation remains `manual_pending` or `blocked` is not ready. Narrow the claim, obtain evidence, or leave it `preliminary` in the state ledger.
- Keep citation locations and status in the source evidence card. Follow `evidence-and-review.md` for claim promotion and `workflow.md` for work-directory routing.
