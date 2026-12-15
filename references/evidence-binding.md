# Page-region evidence in PowerPoint

Use this path when one result can easily be confused with a nearby result and the paper and source figure are available. The same resolved value supplies the editable slide text and the actual words stored in the notes. The source paper, output deck, ledger, and plan each have separate paths.

1. Render and read the original physical PDF page. Use the source image needed by the case. Confirm the exact panel, its comparison groups, units, and what its marks or intervals mean. Keep the source image legible.
2. Inspect native text spans using `python scripts/paper_evidence.py study.pdf --page 1`. The command reports the SHA-256 and native text anchors as fractions from the top left of the crop box. Use the rendered page to choose `[left, top, right, bottom]` around the heading and its claim. Coordinates identify text anchors, so check the rendered figure for glyph extents and adjacent panels.
3. Add the cue and measured value to the contract. Use `field` for a native span such as `Error bars: SD`, or use `exact_text` for one native span containing the expected value exactly once. `figure_sha256` is the digest of the reviewed source PNG. The builder refuses invalid pages, multiple matches, mismatched values or changed files.
4. Reference the fact in the text operation and the actual speaker notes. Write a screen version that fits its existing placeholder and natural oral wording. Any `screen` or `spoken` phrasing contains a single `{value}` token. Review adjacent text and notes for qualifiers copied from a different panel.

For numeric evidence in an exact span, copy the full signed token, including the decimal part and any exponent. For example, a change of −0.60 mV cannot substantiate an increase of 0.60 mV. Check the subtraction order, comparison sign and unit against the page before choosing the screen and spoken wording. Review ranges and split text spans manually when the token boundaries are unclear.

Example `evidence.json` with illustrative digests and bounds

```json
{
  "version": 1,
  "facts": {
    "endpoint-uncertainty": {
      "source": "study.pdf",
      "source_sha256": "<SHA-256 from the actual PDF>",
      "physical_page": 1,
      "bbox": [0.53, 0.08, 0.98, 0.26],
      "anchor": "B 12 h endpoint",
      "field": "Error bars:",
      "expected": "SD",
      "screen": "Endpoint error bars show {value}.",
      "spoken": "The error bars on the 12-hour endpoint are {value}.",
      "figure": "study-endpoint",
      "figure_sha256": "<SHA-256 from the reviewed PNG>"
    }
  }
}
```

Set `"evidence_contract": "evidence.json"` in the plan. Keep any ordinary source entries. Do not redeclare `endpoint-uncertainty` in the plan's `sources`. Add the bound result and figure as follows, using the actual slide layout and fitting the source image into the requested box.

```json
{
  "text": [
    {
      "placeholder": 1,
      "paragraphs": ["12 h endpoint", {"fact": "endpoint-uncertainty"}]
    }
  ],
  "notes": [
    "Lead the audience to the endpoint panel.",
    {"fact": "endpoint-uncertainty"},
    "Close on how the two measurements compare."
  ],
  "figures": [
    {
      "id": "study-endpoint",
      "source": "study-endpoint.png",
      "alt": "Instrument readings in the 12-hour endpoint comparison",
      "box_in": [6.55, 1.88, 5.9, 4.73],
      "evidence": ["endpoint-uncertainty"]
    }
  ]
}
```

Keep the verified input region and resulting source ledger in the requested evidence deliverable. Generate with `python scripts/deck.py build talk.json --pptx talk.pptx --audit slides.json`. After final editing, run `python scripts/deck.py verify talk.pptx --audit slides.json`. This reopens the actual editable paragraphs, notes body and picture objects and checks them against the captured build. Verify after a round-trip edit using the latest trusted ledger. Render the PPTX, since the ledger records object contents and cannot measure graphical overlap or clipping.

## Optional figure extraction from the original PDF

Use the reviewed source PNG when one is available. If the relevant figure is only in the source PDF, locate the complete plot, axes, legends, and insets on the physical page, then use Python with pypdf and Poppler's `pdftoppm` to extract the verified figure area:

```bash
python /skills/weekly-skill/scripts/paper_evidence.py study.pdf --page 4 --figure-box 0.32 0.59 0.81 0.88 --png /app/work/fig1.png
```

The values are illustrative fractions of the source page crop box from its top left. Use the actual observed figure bounds. Check the saved PNG at presentation size, set it as the figure `source`, and use the returned `figure_sha256` in the evidence contract above. Set the contract's separate `bbox` around the native text supporting the claim, which may be outside the displayed figure. Preserve the paper reference in an editable citation and keep any qualifier the audience needs to see. When the renderer is unavailable, use an independently reviewed source image.

Use the regular `inspect` and `build` commands for plans without a region contract. For a PDF that lacks a usable native span, inspect the rendered crop manually and record the resulting locator and checked value. Keep manual checks explicit when creating native charts or tables or handling meanings conveyed only by visual marks. Keep the phrase containing a bound result in its source contract and review the full result for narrative context.

## Final file verification

Keep the panel crop distinct from its caption when the citation must be editable. Check the direction of subtraction, including the sign of a displayed difference, against the original sentence and the units in the panel. Use the ordinary deck build report for export review.

Run `python scripts/slide_proof.py presentation.pptx presentation.pdf build.json --base /app/work --out /app/work/export-review.json`. Use the actual file paths. Set `--base` to the original plan directory for relative evidence paths. For an existing PDF, use the exact export of this revision. Add `--render` only for a new PDF path with LibreOffice available. Requires Python 3.9+, lxml and either pypdf or Poppler pdftotext. Only the pypdf route measures page dimensions.

Example output for a checked two-page synthetic deck is `{"status":"checked","pages":2,"issues":0}`. Review the per-page source hashes, native notes, picture bindings and extracted text. Exit 2 indicates a review item or missing input. Text extraction can reorder columns or miss glyphs. Compare actual previews with the native pages and record any unresolved issues. If needed use `pdftoppm -png -r 120 presentation.pdf /app/work/slide`. Keep evidence in the ledger. Map the checked artifacts and uncertainties to the case's exact result fields.
