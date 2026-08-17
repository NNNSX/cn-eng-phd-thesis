# Output Hygiene

## Goal

Prevent process traces from entering thesis sources, PDF metadata, figures, captions, comments, review reports, or delivery packages.

## Scan Scope

Scan TeX, bibliography, Markdown, captions, SVG or diagram sources, file names, metadata candidates, and approved delivery files. Scan visible PDF text and metadata when tooling supports it.

## Policy Decisions

Use `assets/output-hygiene-policy.yaml`. The policy targets process traces and writing provenance, not ordinary technical terms such as prompt engineering, instruction tuning, language models, or statements that data are generated from a distribution. An unclassified hit blocks delivery until the user decides whether it is an approved research-context exception.

## Never Emit

- Instructions, prompt fragments, chat content, internal reasoning, task labels, tool names, or system self-descriptions.
- Claims about the origin of prose or automated writing process.
- Process notes in TeX comments, figures, captions, appendices, metadata, or submission archives.

## Exception Handling

Technical references to machine learning or language models are allowed only when required by the research subject. Copy the policy into `.thesis-work/`, explicitly declare `language_generation_or_dialogue` only for an approved text-generation or dialogue thesis, and record a project-specific exception with all fields below. Do not silently whitelist broad categories of text.

```yaml
project_research_contexts:
  - language_generation_or_dialogue
academic_exceptions:
  - path_glob: "chapters/dialogue-examples.tex"
    regex: "(?s)用户：.*助手："
    reason: "Verified dialogue-system example required for the method explanation."
    research_context: "language_generation_or_dialogue"
    pattern_ids:
      - chat_transcript
```

Use a narrow `path_glob` and a regex that matches only the intended hit. The exception regex is applied to the scanner's matching fragment, not the entire file. For a multi-line hit, use `(?s)`, `[^\n]*\n`, or `[\s\S]*`; ordinary `.` does not cross a newline. The scanner rejects an exception without a non-empty `path_glob`, `regex`, `reason`, `research_context`, and `pattern_ids`. Only `chat_transcript` and `writing_assistance` can be excepted, and only when their declared research context appears in `project_research_contexts`.
