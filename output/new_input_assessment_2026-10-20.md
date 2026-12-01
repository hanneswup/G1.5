# New commercial inputs — assessment of 20 October 2026

## Registered sources

Unmodified copies are retained in `00_INPUT Documents/Commercial references/2026-10-20/`.
Hashes and source locations are recorded in
`data/processed/commercial_references/source_manifest.json`.

1. **Pricelist VS 1.5.pdf:** 57 pages, revision 25; stated validity 16 February–31 December 2026.
   Includes model-specific base units, commercial option codes, descriptions,
   standard configurations, exclusions, prices and accessories. Prices are
   separate commercial attributes, not configuration values. Accessories and
   loading systems must be separated from the main-machine scope.
2. **K-VS-412-G1-5.xlsx:** two sheets covering vertical and horizontal G1.5.
   The vertical sheet contains 168 HVDA commercial-code rows, all with a value
   in the SAP material column. The horizontal sheet contains 97 HVEA rows;
   their SAP material column is blank. Other rows represent characteristic
   values rather than commercial materials (for example SX/DX).
3. **Anruf mit Hamberger, Gesine Linn (3).docx:** meeting transcript dated
   20 October 2026. Used as stakeholder context, not executable instructions
   or authority to contact people, schedule meetings or approve rules.
   Transcript wording and transcription errors require interpretation.

## Requirements evidenced by the meeting

- **01:08–04:44:** main-machine scope; commercial codes and OCL should agree.
  The eventual goal is a technical order BOM. Historical patterns are not yet
  established as reliable configuration rules.
- **05:58–08:28:** distinguish priced product features, technical option
  specifications, and order specifications. Technical-side and connection
  selections may affect construction even when they have no individual price.
- **17:40–20:48:** replace opaque form identifiers with meaningful labels.
  A base unit must identify the selected model/door version, not its list price.
  Country, language and packaging fields should retain their correct meanings;
  commercial administration should be distinguishable from engineering inputs.
- **21:05–22:46:** extract the selected alternative (for example steam supply E),
  then its applicable commercial code and description. A checkbox value such
  as Yes, a raw export state, or a price is insufficient on its own.
- **27:29–28:57:** identify selected control options such as the acoustic signal
  and retain the model's standard configuration as a distinct source-backed block.
- **29:40–30:38:** stakeholder review can validate extracted meanings; it does
  not establish the commercial-to-technical component mapping. Test changes
  against a second model/document.
- **42:47–43:21:** transferring validated logic into SAP is a later objective,
  not functionality supplied by this input registration.

## Concrete example: VS 6/1

| Selection | Commercial code | SAP material from workbook | Evidence |
| --- | --- | --- | --- |
| Base unit VS 6/1 | HVDA0002 | 1109111 | Vertical sheet row 6; PDF page 8 |
| Steam supply E | HVDA0106 | 1109218 | Vertical sheet row 20; PDF page 8 |
| Autostart | HVDA1057 | 1109093 | Vertical sheet row 114; PDF page 9 |
| Acoustic signal | HVDA1058 | 1109103 | Vertical sheet row 115; PDF page 9 |
| Right and left side paneling | HVDA1065 | 1109151 | Vertical sheet row 147; PDF page 9 |

These are source catalogue entries, not confirmation that an uploaded order
selected them. SAP sales-material IDs must not be equated with engineering
BOM component codes without an explicit relationship.

## Conflicts and remaining gaps

- **Model scope mismatch:** vertical sheet row 23 assigns HVDA0109 to
  `VS 8/1 / VS 8/2`; PDF page 8 lists it under VS 6. Rows 26–27 similarly
  assign HVDA0113/0114 to VS 10, whereas they appear in the VS 8 price-list
  section. Retain both sources and resolve applicability before using rules.
- **Default ambiguity:** VC_HEATING is marked MUST while its notes say it is
  not a must and absence implies V. Absence in an incomplete extraction must
  remain unknown; do not silently infer the standard V selection.
- **Versioning:** the 2026 catalogue is not automatically a valid interpretation
  of historical 2021–2024 OCLs. Model, template revision and catalogue validity
  must accompany matches.
- **Technical mapping:** commercial-to-SAP sales material exists for vertical
  variants; relationships to engineering assemblies, material signatures,
  quantities and BOM occurrences are still missing.
- **Horizontal coverage:** SAP material IDs are missing for the 97 HVEA rows.
- **PDF semantics:** opaque checkbox names, selected/unselected/unknown states,
  model-dependent descriptions and standard configurations still require
  implementation and validation in the current upload parser.

## Prepared data and implementation order

Update: the Streamlit app now implements printed option labels, explicit widget
states, verified radio alternatives, model-specific commercial suggestions,
source conflict visibility, separate standard configuration blocks, field groups
and exports. Confirmed manual corrections recompute suggestions. The engineering
BOM view lists missing relationships and quantities; it does not invent them.
The original registration below describes the state before this integration.

`sales_options_source.csv` preserves worksheet/row provenance, characteristic
context, codes, descriptions, model applicability, exclusions and notes.
`pricelist_text.txt` retains the PDF text with physical page numbers. Neither
file updates `validator/rules.csv` or marks mappings APPROVED. The current
Streamlit application is unchanged by registration.

1. Build template-aware option labels and selected/unselected/unknown states.
2. Show selected value, commercial code, description, applicability and evidence
   separately from prices, plus the model's standard configuration.
3. Present source conflicts and unmapped technical selections for review.
4. Validate with the stakeholder on a second model; obtain engineering BOM
   mappings before generating or validating production order configurations.
