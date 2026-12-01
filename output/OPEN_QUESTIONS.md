# Questions for Steelco – review before phases 5–7

## Background

The objective is to translate customer selections into an order-specific bill of materials (BOM). Three sources need to align:

- **OCL / options checklist:** What did the customer select?
- **Master BOM:** Which assemblies and components are available for the machine model, including alternatives?
- **Historical order BOM:** Which components were recorded for a previous order?

Run 1 completed data analysis and baseline comparison (phases 0–4). Configuration rules and an operational configurator have not yet been produced. The questions below address missing business definitions, conflicting instructions, and limitations in the reference data.

The analysis compared **50 orders across 27 exact machine models**. Approximately **54.9% of master component/order pairs were absent from the corresponding historical BOMs**. This is not a configurator error rate: the baseline still includes unresolved alternatives, structural nodes, and possible revision differences.

## Open questions

### Update after the discussion on 16 October 2026

The additional transcript, CPQ presentation and schematic clarify the intended sequence: first locate historical consumed materials in the super-BOM for each production order; then join the order-specific evidence to the OCL and investigate patterns. The presentation includes a dedicated G1.5 process slide (page 6). None of Q01–Q12 is fully resolved: no approved technical mapping or structure-processing definitions were supplied. See [ADDITIONAL_INFO_REVIEW.md](ADDITIONAL_INFO_REVIEW.md) for source references and implications.

| ID | Priority | Question |
| --- | --- | --- |
| Q01 | HIGH | Which Available options checklist revisions are approved? Should the newer Order check list VS … Rev.04 or VS1/VS2 formats also be included? The current run strictly follows the specified header requirement. |
| Q02 | HIGH | Please provide a confirmed mapping from OCL selections to AS400 GR / VARIANTE / Variables. Which alternative groups are mutually exclusive, and which groups are additive? |
| Q03 | HIGH | Does Tp identify the material type of the child/current node? Is only type 0 a phantom, or do other types also represent linking nodes? What do Ta/Tg mean? |
| Q04 | DEFERRED | Per user instruction on 19 October 2026, disregard negative-quantity processing for now. No clarification is required for the current step; the technical interpretation remains unresolved. |
| Q05 | HIGH | One rule prohibits automatically adding missing non-phantom intermediate parents, while a later instruction requires their reinsertion. Under what conditions is a missing non-phantom parent node acceptable, and when must it be restored? |
| Q06 | MEDIUM | Decodifica uses M/C instead of the Legenda's EV/EI, and P and S/D are missing. Please confirm whether Decodifica is the authoritative mapping. |
| Q07 | HIGH | Which HISTORY_ONLY materials are explained by historical revisions/master changes, and which require a missing official master relationship? Do not derive artificial parent relationships from historical code presence. |
| Q08 | MEDIUM | Do H-code endings such as CS/CZ/CX really encode a revision in the final letter, or are they manufacturing/drawing suffixes? An explicit revision reference table would provide stronger evidence. |
| Q09 | HIGH | For scanned or missing OCL selections, please provide fillable PDFs or verified selection tables. May stored form defaults be treated as confirmed customer selections? |
| Q10 | MEDIUM | How should order dates and master validity dates be used? The historical source does not provide a reliable date; a time-based backtest requires dependable date values. |
| Q11 | MEDIUM | Are the vs080 and vs08 masters distinct technical variants or aliases? Until confirmed, they remain separate. Normalization is not used to force a match. |
| Q12 | MEDIUM | The validation file VS08PVD_0I03.xlsx contains cached NO BOM/#REF! values. It currently serves as a reference for investigating errors, rather than ground truth for automatically generated results. |

## Why these questions matter

### Reliable customer selections — Q01 and Q09

The checklists use different templates and revisions. Some selections cannot be reliably extracted from scanned PDFs or form fields. A stored default may exist without the customer having actively selected it.

Treating a missing or unreadable value as “No” could remove required components. Approved templates and verified selections are therefore needed before deriving configuration rules.

### Translating options into assemblies — Q02

The OCL describes customer options, while AS400 represents groups, variants, and variables. The authoritative mapping between them is still missing.

For example, if the master contains two alternative assembly versions, we need to know which OCL selection activates version A and excludes version B, or whether both may be included. Until this is confirmed, unresolved alternatives remain in the baseline, making it larger than the historical order BOM.

### Processing the BOM structure — Q03–Q05

- **Phantom nodes:** These may organize components without representing a separately required physical assembly. Their material types and the treatment of their children must be confirmed.
- **Negative quantities — deferred:** Per user instruction on 19 October 2026, ignore their processing effects for now: do not apply subtraction, cancellation or branch removal based on negative quantities. This question does not block the current mapping work.
- **Missing intermediate parents:** If a required component remains but its parent assembly is absent, the rules must define whether and when that parent should be restored.

Without these definitions, a component list could appear plausible while its assembly structure is incorrect.

### Model and revision differences — Q06–Q08, Q10 and Q11

Differences between master and historical BOMs may reflect conflicting model-code definitions, potential aliases such as vs080/vs08, older component revisions, manufacturing/drawing suffixes, or master changes made after an order.

Confirmed definitions and reliable dates are needed to distinguish these effects from customer options. Otherwise, an engineering change could incorrectly become an option rule.

### A reliable validation reference — Q07 and Q12

Some historical materials do not exist in the assigned current master. They may reflect older revisions, missing official relationships, or another explanation requiring review. Historical code presence alone does not establish where a material belongs in the master structure.

The supplied validation workbook contains cached NO BOM/#REF! values. It is currently a reference for investigating problems rather than an authoritative expected BOM. A verified reference is needed to evaluate generated results reliably.

## Recommended next clarification

The next practical step, clarified by the 16 October discussion, is to **produce a reviewable mapping of historical materials to master occurrences and hierarchy paths per order**, explicitly distinguishing unique matches, ambiguous occurrences and unmatched materials. Existing code-level comparisons provide a starting point but do not establish a verified historical assembly structure.

Then investigate OCL patterns and validate candidate rules with the business. **Q02 remains the highest-impact rule clarification**, supported by reliable OCL selections from Q01/Q09; a complete predefined mapping is not a prerequisite for preparing the historical occurrence review. The structure and revision questions remain necessary before treating the resulting BOMs as technically verified.

Supporting evidence: [ASSUMPTIONS.md](ASSUMPTIONS.md), [04_findings.md](04_findings.md), and [REVIEW_HANDOFF.md](REVIEW_HANDOFF.md).
