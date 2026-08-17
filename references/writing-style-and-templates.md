# Writing Style and Templates

## Style Priority

Apply style in this order:

1. University, school, and degree-template requirements.
2. User-supplied advisor preferences or approved chapters.
3. Established Chinese engineering conventions.
4. A restrained, evidence-led default.

Learn structural habits from approved examples without copying sentences or importing another paper's voice.

## Default Prose Rules

- Define terms, symbols, and assumptions before using them.
- State the setting and conditions before reporting a conclusion.
- Separate result, interpretation, and limitation.
- Use one Chinese term, English name, abbreviation, and symbol per concept.
- Reserve strong words such as first, optimal, significant, and solves for claims with explicit evidence.
- Prefer bounded language when evidence is limited: under the stated setting, the results indicate, or the method provides a feasible approach.
- Avoid empty significance claims, marketing language, repeated summaries, literal English syntax, and unsupported universal statements.

## Surface Expression and Cross-Chapter Consistency

Review prose by asking whether it is specific to the stated setting, has a real logical function, is supported by available evidence, and follows the approved template. Do not use a phrase blacklist or treat a familiar construction as an error by itself.

- Replace a generic field-development opening with the concrete engineering setting, constraint, and unresolved problem when the background sentence does not advance the thesis line.
- Require a stated mechanism, supported finding, boundary, or measurable consequence before retaining a broad significance or contribution statement.
- Retain discourse markers only when they express an actual sequence, contrast, cause, or conclusion. Do not force lexical variation when a repeated structure is technically useful.
- Split a sentence when several independent relations obscure its subject, condition, or conclusion. Do not apply a fixed character-count limit to technical Chinese prose.
- Compare the abstract, introduction, and conclusion by their roles: the abstract states the completed work and findings, the introduction motivates and frames the problem, and the conclusion consolidates evidence and limits. Flag repeated text only when it adds no role-specific value.
- Treat recurring title patterns, nominalized phrasing, and parallel lists as review cues, not prohibited forms. Keep them when they make the technical relation clearer.

### Terminology Decisions

Use `assets/term-glossary-template.md` for core terms, abbreviations, and symbols that recur across chapters or originate in multiple papers. Store the working copy under `<thesis-name>.thesis-work/`.

- Consult the table before drafting or revising a chapter, then record genuine new variants for review.
- Lock a term only with user confirmation, a template rule, or an approved-chapter basis; do not infer correctness from first occurrence.
- Report mixed forms and affected locations. Do not silently normalize a project or overwrite a potentially valid new technical term.

### Review Boundary

This review improves specificity, readability, consistency, and compliance with the approved academic style. It does not target or promise any outcome from content-origin or automated-detection systems. Process traces and writing provenance remain the separate delivery concern defined in `output-hygiene.md`.

## Dissertation Structure Prompts

Use this as a common Chinese engineering PhD route, not as a replacement for the university template or approved chapters. Treat all stated quantities, lengths, and structures as defaults unless those authorities specify otherwise.

### Chapter 1: Introduction (绪论)

Build the chapter around the research line in `workflow.md`:

1. State the engineering setting, constraint, and unresolved problem before discussing significance. A useful opening identifies a scenario and limitation; an inadequate opening only asserts that a field is important.
2. Classify domestic and international work by meaningful technical dimensions. For each class, explain what it solves, what remains, and how this thesis differs, with citations for factual comparisons.
3. Turn the remaining limitations into explicit research gaps, then map those gaps to the research contents and verified innovation points.
4. Present normally three to five innovation points, subject to the school, department, or user template. Apply the evidence and consistency rules in `evidence-and-review.md` rather than inflating paper-level contributions.
5. Explain how chapters depend on one another along the thesis line. Use a short dependency explanation or mapping; create a structure diagram only when the template, advisor, or thesis narrative genuinely needs one.

### Chinese Abstract

Use a compact problem-and-context statement, followed by method, quantitative findings, conclusion boundary, and template-compliant keywords. Include only conditions needed to interpret reported results; do not attempt to reproduce the full experiment configuration. Every conclusion must be supported in the thesis. Use the innovation summary as the factual source, while adapting wording to the abstract's role rather than copying the introduction.

### English Abstract

Keep the Chinese abstract's structure, terminology, numbers, and conclusions aligned. A common convention uses past tense for completed work and present tense for conclusions, unless the template or approved English abstracts establish another convention. Do not introduce an English-only claim.

### Technical Method and Experiment Chapters

For each technical chapter, define the system, notation, objective, constraints, assumptions, method motivation, procedure, complexity, and applicable boundary. State datasets or scenarios, configurations, baselines, fairness conditions, metrics, results, and limits. Do not hide dependencies in prose or infer general validity from one scenario.

### Conclusion and Future Work

Summarize only completed contributions and findings supported in the thesis. Keep future work distinct from completed work, and bind each future direction to a limitation already established in the text. Check the abstract, introduction, and conclusion against the innovation summary for the same innovation identifier, technical object, key values, conditions, boundaries, and conclusion direction; allow role-appropriate equivalent wording.

When required by the school, provide bilingual figure and table titles and keep their terminology consistent with the text.

## From Papers to Chapters

Use published papers as evidence and source material, not as a chapter sequence. Build the chapter from the thesis architecture and claim ledger before deciding how material from papers is allocated.

### Depth and Continuity

- Restore derivations, proof details, assumptions, and applicability limits when they are necessary to verify the chapter's argument.
- Document the experiment configuration needed for reproduction, including data construction, parameters, environment, random seeds, and evaluation protocol where applicable.
- Retain failure cases, ablations, and negative results when they affect a conclusion boundary, reproducibility, method choice, or engineering applicability. Place unrelated exploratory detail in an appendix or work record instead of the main argument.
- Open each chapter by locating its subproblem, preceding dependency, and claim-backed contribution. Close it with the supported conclusion, its boundary, and the connection to the next chapter.
- Keep terms, abbreviations, and symbols aligned with the working term glossary across chapters.

| Review level | Paper-oriented source | Degree-chapter revision |
| --- | --- | --- |
| Paragraph | Compresses a contribution for a focused publication audience. | Rebuilds the argument's objective, premises, evidence, and boundary within the thesis line; direct pasting is inadequate. |
| Language | Assumes paper-local context and author perspective. | Defines chapter-local context and uses a thesis-level research narrative where needed; never apply a fixed phrase substitution. |
| Figures and tables | Prioritizes the smallest persuasive result set and concise captions. | Supplies conditions, sample information, and interpretation required by the chapter claim, subject to approved reuse status. |
| Citations | Focuses on the paper's immediate technical comparison. | Broadens the introduction's review by technical dimension and distinguishes thesis-level context from paper-level related work. |

Do not organize chapters solely by publication order. A paper-collection structure is appropriate only when the school permits it and both the thesis line and inter-chapter argument support it. Otherwise, combine results from multiple papers for a system-level chapter or distribute one paper across chapters according to the argument being established.

## Output Boundary

Do not place process statements, internal labels, instructions, or tool provenance in drafts, comments, captions, appendices, metadata, or review reports. See `output-hygiene.md` before writing deliverable text.
