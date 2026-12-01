# VS08 Validator

Start with `python -m streamlit run streamlit_app.py`, then open http://localhost:8501.
The English interface has three pages:

1. **Checklist review**: upload an order checklist PDF, click **Extract PDF**, review and confirm values, then **Save review**. Commercial references, standard configuration, engineering gaps and original source data are tabs on this page.
2. **Model validation**: use **Continue to model validation** to carry the checklist features forward. The app suggests an exact VS08 model only when the required features are available. Missing values stay unresolved. Confirmed saved edits override extracted values; unsaved changes do not. Without a checklist, enter the actual order features manually. Model consistency is not approval of the complete BOM.
3. **BOM explorer**: use **Open matching BOM**, or select a model and source directly. Supplied order BOMs and the master scope remain separate. Searches filter the display; Excel and CSV downloads retain all source positions. A model without a supplied order BOM shows its master scope including alternatives, clearly identified as unconfigured.

## Test example

Upload `Input OCL/150-26_26000398_VS08NES-0003/OCL 150-26_26000398.pdf`.
Its letter-size Rev.03 layout supports extraction of three base features only:
VS 8/1, electric steam supply, utility room left. These suggest VS08NES.
Review the values and click **Continue to model validation**, then **Open matching BOM**.
The supplied reference for order 26000398 has 636 positions. Filename matching selects the reference, not an independently verified order assignment.

Rev.03 commercial options and other requirements are not automatically extracted.
The upload displays this limitation. These fields require manual review. The reader retains page and bounding-box evidence and does not infer a selection from an unmarked printed list.

Supported A4 Rev.04 flattened checklists use the existing vector/text reader and blank-template controls. Supported form-based checklists retain semantic field extraction. Unknown templates and scans require manual review; OCR is not available. Re-extract older uploads for extraction version 5.

## Evidence and exports

Model validation covers all 20 exact VS08 codes from the uploaded list. VS080 remains separate from VS08 until equivalence is confirmed. Each model displays source coverage, reference conflicts, historical material candidates and next checks. Frequency is not an installation rule. Source material descriptions and filenames remain in their original language.

The new VS08NED master export is missing its level-0 beginning. It is flagged as potentially incomplete. The BOM explorer retains the existing processed source; it does not silently replace it with this incomplete upload.

`python export_vs08_logic.py` refreshes `VS08/<model>/Prueflogik.json` with English rule and evidence content.

Reviews and PDFs are stored on the app server under `data/uploads`, or `G15_UPLOAD_DIR` if configured. Confirmed edits are saved separately, preserving original extracted data. A browser session has one active checklist. Commercial sales IDs are references and do not establish engineering installation positions or quantities.

The separate prototype, historical-analysis and reverse-validator entries have been removed from the main navigation. Their underlying analysis tools remain in the repository. Fully automatic configured BOM generation still requires approved option rules, quantities, hierarchy and an independent expected BOM.

## Derive a new order-specific BOM

From Model validation choose **Derive order BOM**, or switch BOM explorer to
**Generate order BOM**. Review the occurrence-level assembly decisions, enter the
order reference, machine quantity and reviewer, and confirm the current inputs.
The app derives a new engineering draft from the master and selections. It no
longer needs to copy a supplied order BOM. Unknown branches, unmapped selected
options and invalid quantities remain open. Excel output includes order quantities,
selection audit and a frozen configuration fingerprint. See
[Order BOM derivation](ORDER_BOM_DERIVATION.md) for scope and status definitions.
