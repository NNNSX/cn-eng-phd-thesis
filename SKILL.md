---
name: cn-eng-phd-thesis
description: Plan, draft, inspect, revise, and safely deliver Chinese engineering PhD theses in LaTeX, especially for communications, computer science, and intelligent systems. Use for 中文博士论文、毕业论文、送审、答辩、LaTeX 编译, or when working from published papers, submissions, experiments, thesis outlines, figures, references, or a university LaTeX template; when reviewing a chapter or full thesis; or when preparing a verified submission package.
---

# Chinese Engineering PhD Thesis

Build a defensible thesis from traceable evidence. Preserve the user's template, research status, terminology, and files. Treat all review results as simulations, never as institutional approval.

## Start Safely

1. Identify the request mode: diagnose, ingest materials, build an outline, draft or revise, simulate review, inspect figures, compile, deliver, checkpoint, or restore.
2. Identify the LaTeX root, main file, citation engine, and university requirements before changing files.
3. During initialization, ask whether language generation or dialogue is the confirmed core research subject. Set `language_generation_or_dialogue` only after the user confirms it; never infer it from a title, model name, or chapter text.
4. Default to read-only. Obtain one confirmation for each continuous work scope: target and protected files, allowed writes, checkpoints, compilation, and packaging. Request a new confirmation when the scope expands.
5. Keep the thesis root, work directory, backup directory, and delivery package separate. Never place internal analysis, instructions, or process logs in the thesis source tree.
6. Read the relevant reference before substantive work:
   - Architecture or ingestion: `references/workflow.md`, `references/evidence-and-review.md`, `references/citation-integrity.md`, `assets/thesis-state-template.yaml`, `assets/claim-ledger-template.md`, and the source or experiment template when applicable.
   - Drafting or revising: `references/writing-style-and-templates.md` and the working term glossary when present; also read `references/evidence-and-review.md` when a core claim changes.
   - Simulated review or defense preparation: `references/evidence-and-review.md`, `references/citation-integrity.md`, `assets/review-report-template.md`, and the defense evidence matrix when applicable.
   - Figures or tables: `references/visual-argument-review.md`.
   - Compiling or packaging: `references/latex-delivery.md`, `references/output-hygiene.md`, and `assets/delivery-manifest-template.yaml`.
   - Checkpoint or restore: `references/workflow.md` and `assets/snapshot-manifest-template.yaml`.

## Evidence Rules

- Assign a source, version, maturity status, and reuse status to every material used for a core claim.
- Distinguish published, accepted, submitted, preprint, complete experiment, preliminary experiment, and unverified material.
- Block a core claim when its evidence is missing, conflicting, unverified, or linked to an unknown reuse status.
- Do not solve an evidence failure with softer wording alone. Either obtain evidence, narrow the claim to the evidence, or remove it from the core contribution.
- Never invent data, citations, author contributions, publication status, permissions, review results, or theorem proofs.

During planning and early drafting, keep a lightweight provisional ledger and validate its structure without `--strict`; label unsupported material as preliminary or unverified. Do not block an outline or a non-core initial draft merely because a full state file is absent; create it incrementally in the work directory at a natural checkpoint. Apply `--strict` only before a claim becomes a core contribution, enters a final chapter, or supports a delivery decision.

## Writing and Revision

Use the user's approved thesis style first. Then apply restrained Chinese engineering prose: define before using, state conditions before conclusions, distinguish observations from interpretations, bind strong claims to evidence, and consult the working term glossary for cross-chapter concepts.

When revising, report what already works, blocking issues, the smallest useful revision, optional improvements, remaining risk, and a stop condition.

Do not copy paper text into the thesis without reuse approval and a documented rewrite strategy. Do not claim similarity, copyright, or university-policy clearance; identify the material requiring human confirmation instead.
See `references/writing-style-and-templates.md` for paper-to-chapter rewriting.

## Writing Boundary

Before modifying a thesis file:

1. List target files and protected files.
2. Produce a change summary or patch preview.
3. Create a pre-change checkpoint with `scripts/snapshot_project.py` after approval.
4. Edit only approved target files.
5. Validate the affected project and create a post-change checkpoint only after successful validation.

Never bulk rename, delete, move, reset a template, or reformat a project without explicit confirmation.

## Non-Bypassable Gates

Treat a failed deterministic check as a block for its declared scope. Do not replace it with reassuring prose, a weaker claim, or a manual assertion that it is probably acceptable.

- Before marking core claims ready: run `validate_thesis_state.py --strict`.
- Before marking a delivery package ready: run `verify_delivery_gate.py` with the state file, delivery manifest, hygiene target, build log, and verified checkpoint. Any nonzero result prevents a delivery-ready conclusion; exit code 3 permits only an explicitly labeled candidate package.
- Before restore: run `snapshot_project.py preview-restore`; require explicit confirmation for `restore`.
- Before declaring a figure visually acceptable: render the final PDF page and inspect it. A missing renderer is `unverified`, never a pass.

These gates enforce file, evidence, hygiene, build-log, and checkpoint conditions only when run. They do not replace the user's approval, university rules, or expert judgment; therefore always report the commands and outcomes used for a delivery decision.

## Review Modes

Use these as simulated perspectives only:

- Advisor: thesis line, contribution chain, chapter balance, and research scope.
- Peer: method validity, assumptions, baselines, reproducibility, and conclusion boundaries.
- Simulated blind review: novelty, rigor, completeness, and compliance risks.
- Language: terminology and symbol consistency, Chinese academic style, ambiguity, template-like or empty expression, cross-chapter repetition, unsupported rhetoric, and template-local formatting consistency.
- Defense: likely questions, evidence available to answer them, and preparation gaps.

Label every report: "模拟审阅，仅基于当前输入材料，不代表导师、学校、期刊或正式盲审结论。"

## Figures and Tables

Treat each visual as evidence, not decoration. Link each key figure or table to its claim, source data or model, version, reuse status, and visual verification state.

- Use real data or verified statistics for data figures.
- Keep architecture and logic diagrams technically faithful to the actual system.
- Render pages before judging legibility, layout, color, clipping, or grayscale behavior.
- If rendering is unavailable, report the visual item as unverified.

## Delivery Hygiene

Never write process traces, instructions, chat content, tool names, system self-descriptions, or writing provenance into thesis text, comments, figures, metadata, review reports, or delivery files.

Research terms such as artificial intelligence or large language models remain allowed only when academically necessary. Treat model-assisted drafting as blocked by default. Allow an exception only for a user-confirmed language-generation or dialogue thesis, with a project-specific context, path, pattern ID, regex, and reason. Use `assets/output-hygiene-policy.yaml` and `scripts/scan_delivery_hygiene.py` before delivery.

## Prerequisites

Require Python 3.9+ and PyYAML for the validators. Use Poppler's `pdftoppm` to render pages and `pdftotext` plus `pdfinfo` to inspect PDF text and metadata. Do not install dependencies automatically. Missing tools produce `unverified`; allow a candidate package with that status only after user acknowledgement, but never call it delivery-ready.

## Scripts

- `validate_thesis_state.py`: validate structured project, source, claim, experiment, figure, and review records.
- `scan_delivery_hygiene.py`: scan files and metadata candidates against the hygiene policy.
- `validate_delivery_package.py`: validate a manifest and reject unsafe, external, linked, or unapproved files.
- `snapshot_project.py`: create and verify local checkpoints; restore only after preview and confirmation.
- `inspect_latex_project.py`: identify the main TeX file, included chapters, bibliography engine, and missing includes without writing files.
- `summarize_latex_build.py`: summarize build errors, unresolved references and citations, duplicate labels, and layout warnings from a log.
- `render_pdf_pages.py`: render selected PDF pages to an explicit external directory for visual verification.
- `verify_delivery_gate.py`: run the strict evidence, manifest, hygiene, build-log, and checkpoint gates as one non-bypassable delivery check.

## Delivery Completion

Report a candidate package when unavailable checks are explicitly marked unverified. Report a submission package as ready only when all relevant checks pass, core claims have active non-conflicting evidence, reused materials have approved status, the delivery manifest contains only approved paths, and outstanding risks are visible to the user.
