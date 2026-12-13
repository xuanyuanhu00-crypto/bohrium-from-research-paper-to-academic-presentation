---
name: research-paper-to-academic-presentation
description: Convert a paper and the supplied PowerPoint template or starting deck into an editable academic talk with an audience-appropriate narrative, slide-level scientific evidence, speaker notes, and verified previews.
---

# From Research Paper to Academic Presentation

Read `/input/case.json`, `task.md`, the actual paper, supplied template or starting presentation, visual assets, and the exact work order. Preserve `case_id`, all `output_contract` fields and types, and requested output paths. Work in `/app/work` and write final artifacts under `/app/output`. Record the target audience, exact slide count, time limit, language, required slide order, template role and required notes before selecting content. Use descriptive scientific summaries and handle safety-sensitive material at a non-operational level.

## Build a talk that fits the evidence and the audience

- Start with the question, what the paper actually contributes, the evidence needed to understand it, and the limits that affect interpretation. Read the full relevant paper. Inspect original tables and render the original figure pages when layout, captions or symbols matter. Record page index or printed page, section, figure panel, table row, comparison condition, units and uncertainty. Separate the authors' results, external evidence and schematic illustrations. Keep unanswered questions and association-versus-causation boundaries visible where they affect the result.
- Budget time and pages for the stated audience. Plan one purpose and supported central claim per slide, with a small number of evidence-bearing objects. Provide only the methods detail needed to interpret the results. Use the paper's actual figure/table panels and preserve scales, conditions, uncertainty labels and source IDs. Recreate an editable native chart or table only from source values, using the requested native actions or office tooling. For a supplied source figure, retain its legibility and label it as a source figure. Do not redraw missing data from prose.
- Write speaker notes as prompts for interpretation and transitions, with enough context to explain the displayed evidence and limits. Keep claims and figure/table references traceable via visible citations where required and exact locators in the evidence ledger. Reserve a slide for the conclusion or limitations if the work order calls for it. Keep the exact requested slide count.

## Bind easily confused figure claims before writing the slide

- Read the work order and `environment/resources.yaml` if provided. When a claim depends on a figure panel whose value, comparison condition, units or uncertainty can be confused with a neighboring panel, render and inspect the original PDF page. Use [page-region evidence](references/evidence-binding.md) for a readable native text layer and a retained source image. Record the PDF digest, physical page, panel region, heading and exact source value first. Reference the fact ID from both the editable slide paragraph and the spoken paragraph, and attach its figure object. Keep the source value in the contract and use it to generate the two phrasings.
- For scanned pages, detached captions, unreadable text layers or tools that cannot attest the region, check the original crop directly and compare the editable text and actual spoken text against that crop. Record the exact locator, value and which checks were manual. Verify numbers, statistical conditions, uncertainty and source limitations across all slide text, notes and previews. Cite any limitation that changes interpretation.

## Use the actual PowerPoint package

- For a starter edit, copy and inspect it before changes. Preserve the original masters, layouts, theme, paper size, logos and unrelated editable content. Select the existing shape or placeholder to edit. For template-based creation, use the actual supplied slide layouts and their placeholders. Match the effective fonts and geometry. Use the editable mechanism requested by the case for charts and tables. Keep a targeted change record.
- [The slide workbench](references/presentation.md) documents `scripts/deck.py`. `inspect` lists the actual PPTX layouts and placeholder indices. `build` clones the package, fills the chosen slide-level text slots, inserts permitted source PNGs, attaches speaker notes and records per-slide evidence, while retaining shared styles. Choose a different native operation when a supplied chart, table or complex edit needs specialized behavior. Retain the actual template or starter as the base.
- Export and open the real PPTX, PDF and specified PNG previews. Run `deck.py verify` on the final editable PPTX if it uses a region evidence contract, and inspect the actual spoken notes separately from the evidence citations. Read back the final PDF and preview after every material edit. Render every slide, compare edited pages with the original and inspect text fit, template chrome, figures and units at presentation size. Save the render report with measured clipping or any other remaining issues.
- Write `/app/output/result.json` using the actual case contract. Provide editable deck, required notes, slide evidence map and real render artifacts. Record material gaps, disputed interpretations, template constraints and failed exports separately. Save an honest partial if needed and continue to improve within the runtime budget.

For a source figure inside a PDF, run `python scripts/paper_evidence.py /input/paper.pdf --page 7 --crop 0.12 0.23 0.93 0.61 --png /app/work/fig7.png > /app/work/fig7-source.json` with the physical page and normalized left/top/right/bottom for the intended panel. Inspect the extracted crop for axes, scale bars, labels and relevant conditions. Use the reported image digest as `figure_sha256` and reference the JSON as `crop_manifest` in the corresponding evidence fact when the panel supports the displayed claim.

## Render and finish

For a deck at `/app/output/presentation.pptx`, run the bundled renderer:

```bash
python scripts/delivery.py render /app/output/presentation.pptx /app/output
```

The command uses LibreOffice, pypdf and pdftoppm. Pass `--count` for the exact requested count. If a version of the deck has been exported by the provided native renderer, pass that same version's PDF via `--native-pdf` and its actual version via `--renderer-version`. The export record identifies supplied versus regenerated files. An optional `--witnesses` JSON such as `{"2":["2.10 mV"]}` verifies exact critical visible text on those PDF pages. Inspect every real preview for figure legibility, logical reading order, clipping and alignment.

Write the original root fields and types from the actual case into `result.json`. Check field presence and deliverable files with `python scripts/delivery.py check-result /input/case.json /app/output/result.json --artifact presentation.pptx --artifact presentation.pdf`. Add the requested artifact paths as needed. When a required export cannot be completed, keep the editable draft and record the actual partial status and reason.
