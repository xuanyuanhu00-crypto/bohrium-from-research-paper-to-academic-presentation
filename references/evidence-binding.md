# Page-region evidence in PowerPoint

Use this path when one result can easily be confused with a nearby result and the paper and source figure are available. The same resolved value supplies the editable slide text and the actual words stored in the notes. The source paper, output deck, ledger, and plan each have separate paths.

1. Render and read the original physical PDF page. Use the source image needed by the case. Confirm the exact panel, its comparison groups, units, and what its marks or intervals mean. Keep the source image legible.
2. Inspect native text spans using `python scripts/paper_evidence.py study.pdf --page 1`. The command reports the SHA-256 and native text anchors as fractions from the top left of the crop box. Use the rendered page to choose `[left, top, right, bottom]` around the heading and its claim. Coordinates identify text anchors, so check the rendered figure for glyph extents and adjacent panels.
3. Add the cue and measured value to the contract. Use `field` for a native span such as `Error bars: SD`, or use `exact_text` for one native span containing the expected value exactly once. Set `capture_bbox` to the reviewed full panel on the same physical page. Use Poppler `pdftoppm` with pypdf to render the editable picture directly from that region during the build. When the work order supplies an external picture, use `figure_sha256` with its actual digest instead. The builder rejects wrong pages, mismatched values and captures that do not include the heading and evidence text anchors.
4. Reference the fact in the text operation and the actual speaker notes. Write a screen version that fits its existing placeholder and natural oral wording. Any `screen` or `spoken` phrasing contains a single `{value}` token. Review adjacent text and notes for qualifiers copied from a different panel.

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
      "capture_bbox": [0.505, 0.063, 1, 1]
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
      "alt": "Instrument readings in the 12-hour endpoint comparison",
      "box_in": [6.55, 1.88, 5.9, 4.73],
      "evidence": ["endpoint-uncertainty"]
    }
  ]
}
```

For a separately supplied PNG, set `source` on the named figure and replace `capture_bbox` with `figure_sha256` in the fact. Keep the verified input region and resulting source ledger in the requested evidence deliverable. In Harbor start the command with `python /skills/weekly-skill/scripts/deck.py build` and pass the plan under `/app/work` and outputs under `/app/output`. After final editing, run `python scripts/deck.py verify talk.pptx --audit slides.json` from the Skill folder or with its installed absolute path. This reopens the editable paragraphs, notes body and embedded picture. Render the PPTX and check full marks, labels, clearances and any panel clipping.

Use the regular `inspect` and `build` commands for plans without a region contract. For a PDF that lacks a usable native span, inspect the rendered crop manually and record the resulting locator and checked value. Keep manual checks explicit when creating native charts or tables or handling meanings conveyed only by visual marks. Keep the phrase containing a bound result in its source contract and review the full result for narrative context.
