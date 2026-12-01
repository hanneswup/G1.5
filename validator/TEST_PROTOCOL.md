# Acceptance checklist

Version: reverse validator v0.1, 19 October 2026.

| Case | Action | Expected result |
| --- | --- | --- |
| Synthetic complete translation | Open the unchanged DEMO_ONLY workbook | 2 commercial codes, 2 derived OCL fields, READY_FOR_TEST |
| Missing one AND component | Deselect synthetic material 00002 | No steam commercial code; required steam OCL unresolved |
| Missing option | Deselect synthetic material 00003 | No packaging commercial code; REVIEW |
| Unselected super-BOM | Set FULL_SUPERBOM | BLOCKED; no matched rule output |
| Incomplete declaration | Set confirmation to NO | BLOCKED |
| Unapproved rule | Change a demo rule approval to CANDIDATE | It emits no commercial code |
| Missing official mapping | Open unchanged real-data workbook | REVIEW; no invented commercial code |
| Conflicting OCL values | Add and activate a second synthetic commercial code mapping the same field to another value | CONFLICT, empty derived field value, BLOCKED |
| Incorrect expected value | Enter a different reviewed expectation in OCL_RESULT column G | MISMATCH, BLOCKED |
| Missing expected reference | Leave column G empty | NOT_REVIEWED, never silently considered a successful comparison |
| Leading zeros | Inspect synthetic material 00001 | Preserved as text, exact match |
| Negative quantity effect | Supply negative qty in Python BOM input | Presence rule unchanged; no subtraction or removal |

Automated test results: `output/validator_pytest_results.xml`. Formula structure audit: `validator/formula_audit.json`.

The Python core and edited workbook inputs are tested. Excel recalculation, dropdown behavior and visual appearance require desktop Excel acceptance testing. A full real-data end-to-end test requires approved commercial mappings and reviewed expected OCL values.
