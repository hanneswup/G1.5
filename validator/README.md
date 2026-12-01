# G1.5 reverse validator — v0.1

## Purpose

Test the direction **selected order materials → commercial codes → Order Checklist**.

Start with an existing order material list. This avoids trying to identify one configuration from a super-BOM containing multiple alternatives. A manually selected super-BOM is also supported. An unselected full super-BOM is blocked.

The tool supports multiple commercial codes, as in the supplied conceptual diagram. It does not invent a concatenated commercial machine-code format. Such a format needs an official definition.

## Files

| File | Use |
| --- | --- |
| `G1_5_Reverse_Validator_EN.xlsx` | Editable validator with real master data and an example historical order |
| `DEMO_ONLY_Reverse_Validator_EN.xlsx` | Fully synthetic example demonstrating the complete translation chain |
| `rules.csv` | Maintained BOM-signature → commercial mapping used when rebuilding the real workbook |
| `commercial_catalog.csv` | Maintained commercial → OCL mapping used when rebuilding the real workbook |
| `candidate_rules.csv` | Descriptive material-presence/OCL associations; not approved rules |
| `candidate_backtest.csv` | Leave-one-order-out predictions for the descriptive candidates |
| `results/` | Python evaluation of the real inputs, including rule log, issues and derived OCL |
| `demo_results/` | Separate Python evaluation of synthetic inputs |

The real workbook starts in **REVIEW**. No official commercial-code mapping was supplied in the inspected sources, so its commercial output is empty. The demo contains clearly labelled synthetic `DEMO-CC-...` codes and must not be used as a real G1.5 configuration.

## First functional test

1. Open `DEMO_ONLY_Reverse_Validator_EN.xlsx` in desktop Excel with automatic calculation enabled.
2. `START`: model `DEMO-MODEL`, input `ORDER_BOM`, selection confirmed `YES`.
3. `COMMERCIAL_RESULT`: expect `DEMO-CC-STEAM` and `DEMO-CC-PACK`.
4. `OCL_RESULT`: expect `demo_steam = Synthetic electric` and `demo_packaging = Synthetic crate`.
5. `VALIDATION`: expect `READY_FOR_TEST`.
6. On `BOM_INPUT`, change selection of material `00003` from `YES` to `NO`. The packaging code disappears and required `demo_packaging` becomes `UNRESOLVED`; overall status becomes `REVIEW`.
7. Change `START!B5` to `FULL_SUPERBOM`: overall status becomes `BLOCKED` and no rule emits a code.
8. Restore `ORDER_BOM` and all selections to `YES`.

These initial-state and edited-input scenarios were verified through the Python workbook reader. Excel formula syntax and references were inspected, but formula recalculation and visual layout have not been executed in a desktop Excel session here. This remains a user acceptance check.

## Real-data test

1. Open `G1_5_Reverse_Validator_EN.xlsx`. The bundled historical example is **OdP 24002734 / VS06NED**.
2. `START`: choose the exact model, declare input kind and confirm selection completeness. Changing the model does not load another BOM automatically; replace the input materials as needed.
3. `BOM_INPUT`: paste material codes as text and set `Selected = YES/NO`. The workbook has room for 3,000 input rows. Quantity signs have no netting or removal effects; this tool uses material-code presence.
4. `RULES`: enter an official commercial code against a reviewed material signature, exact model and evidence. All populated material columns are required together (AND). Change approval to `APPROVED` only after review. Maximum 500 rules.
5. `CATALOG`: enter the official commercial code, OCL field, value, evidence and approval. A code may populate several fields, using one row per field. Maximum 500 catalog rows.
6. `OCL_RESULT`: configure required fields (`YES/NO`). New field names can be added in the prepared blank rows. Raw reference values are informational; manually reviewed expected values go in column G.
7. Check `VALIDATION`. Conflicting OCL values, invalid rules and expected-value mismatches block the result. Missing mappings, required values or master matches require review.

The workbook provides a rule audit, positive AND signatures, exact model boundaries, provenance, commercial output and a generated OCL table. It is not a PDF reproduction of the original OCL layout.

## Repeatable Python execution

From the project root:

```powershell
# Rebuild from existing processed data; preserve existing mapping CSVs.
python run_validator.py --prepare

# Build with another order from the analysed 50-order set.
python run_validator.py --prepare --order 21003678

# Evaluate saved Excel inputs independently of cached formula results.
python run_validator.py --workbook validator/G1_5_Reverse_Validator_EN.xlsx

# Generate and execute the isolated synthetic example.
python run_validator.py --demo

# Run automated tests.
python -m pytest -q -p no:cacheprovider
```

The workbook evaluator reads literal values from `START`, `BOM_INPUT`, `RULES`, `CATALOG`, and required/expected OCL columns. Python writes fresh results to JSON and CSV; it does not refresh Excel formula caches.

Mapping CSVs are the rebuild inputs. Edits made only in Excel are read by `--workbook`, but are **not** copied back to the CSVs. Retain edited workbooks under a new name before rebuilding the default output file. Source workbooks/PDFs and Run 1 reports are not changed by this command.

## Rule semantics and limits

- Rules express presence of up to three material codes under an exact model, joined by AND. Several rules for one commercial code act as OR alternatives. Outputs are deduplicated by code.
- A missing or unapproved rule is not evidence of `No`. No absence-based rule or quantity rule is inferred.
- Only selected codes found in the exact official model master can trigger a rule. Unknown materials remain review items.
- Optional occurrence IDs supplied directly to the Python API are checked for identity and duplication. The Excel input intentionally uses code-presence evidence; it does not claim to recover repeated assembly occurrences.
- Candidate precision is a training association, not causal validity or production accuracy. Unreadable/missing targets and raw `/Scelta...` states are not treated as meaningful labels.
- The candidate backtest excludes the held-out order before rule derivation and keeps exact models separate. It compares against extracted raw OCL labels, not certified expected OCLs.
- Unmatched codes, revisions, phantom behavior, parent reinsertion and full assembly reconstruction remain outside the reverse code-presence translation. The tool does not manufacture hierarchy relationships.
- `READY_FOR_TEST` means the configured required-field checks passed for the supplied mapping. It is not an engineering or production release.

## Current data evidence

The initial analysis covers 50 orders and 27 exact machine models. It finds 5 descriptive candidate signatures. In leave-one-order-out checks, 2 of 189 observed option fields are resolved and agree with the raw reference, while 187 remain unresolved. This is approximately 1.1% candidate coverage, **not** 100% configuration accuracy. No official commercial mapping or complete end-to-end real configuration was inferred.

Some candidates link engineering materials to transport or packaging. These can reflect coincidental historical co-occurrence rather than a technical dependency. They require review and are never auto-approved.
