# LaTeX Delivery

## Diagnose Before Editing

Locate the main TeX file, class and style files, bibliography engine, build command, graphics paths, and university requirements. Keep the user template authoritative.

## Build Checks

Check build logs for errors, missing files, unresolved citations, unresolved references, duplicate labels, overfull boxes, and bibliography failures. Render changed pages to inspect captions, tables, references, headers, and figure placement.

If a renderer, required font, or graphic is unavailable, report the corresponding visual check as unverified. Do not convert an unavailable check into a pass.

## Template-Conformity Review

Use the user-provided university template and approved chapters as the only authority for typography and citation conventions. Report inconsistent usage within the project; do not impose a universal style choice.

- Compare unit spelling, capitalization, spacing, and number-unit presentation only against conventions already present in the template or approved text.
- Check that mathematical variables, operators, vectors, and symbols use the template's math conventions; do not rewrite notation merely because another convention exists.
- Check that figure, table, and equation references follow the same project convention for labels, spacing, and punctuation.
- Check citation commands and compressed citation ranges for local consistency with the selected bibliography package and template examples.
- Record suspected mixed forms with file locations and the observed alternatives. Ask the user to decide only when the template provides no basis.

## Delivery Manifest

Build a delivery package only from a user-approved manifest. Reject:

- absolute paths, parent traversal, symbolic links, and files outside the thesis root;
- work directories, backup directories, logs, caches, and unapproved temporary files;
- files with hygiene-policy failures;
- materials lacking active evidence or approved reuse status when required for delivery.

## Completion Report

Report build status, visual verification status, hygiene status, included files, blocked files, unresolved risks, and any checks not run.
