VS08 VALIDATOR - WINDOWS QUICK START

1. Right-click the ZIP and select Extract All. Do not start inside the ZIP.
2. Open the extracted VS08_Validator folder.
3. Double-click Start_App.cmd.
4. The first start installs the app packages into a private .venv folder.
   Internet access and Python 3.11 or newer are required.
5. The browser opens automatically. Keep the command window open.
   Press Ctrl+C in that window to stop the app.

PREREQUISITE
If Python is not installed, install Python for Windows from https://www.python.org/downloads/windows/
with the Python launcher, or ask IT to install it. This ZIP contains the app
and its data; it does not contain Python or an offline package installer.
The launcher does not require administrator rights and does not change
system-wide Python packages. Company policy may restrict PowerShell or pip;
ask IT if the launcher reports that these are blocked.

FIRST TEST
On Checklist review, upload:
Input OCL\150-26_26000398_VS08NES-0003\OCL 150-26_26000398.pdf
Click Extract PDF. Expected: 11 pages, 3 extracted base fields, VS 8/1.
The three features suggest VS08NES: one door, electric steam, utility room left.
Continue to model validation, then Open matching BOM.
Order 26000398 has 636 supplied positions. Excel/CSV exports include all positions.

A second VS08NED OCL/BOM reference pair is also included in Input OCL.

WORKFLOW
- Checklist review: extract, correct, confirm and save fields; export the review.
  Commercial references and engineering mapping gaps are tabs on this page.
- Model validation: check the exact model against doors, steam supply and side.
  Missing values and conflicts remain unresolved. All 20 VS08 codes are listed.
- BOM explorer: view and export supplied order BOMs or the master scope.

CURRENT LIMITS
The supplied Rev.03 PDF reader extracts only the three base model features.
Additional options and order requirements need manual review. A consistent
model is not proof of a complete configured BOM. The new order-BOM workflow derives an engineering draft from reviewed
assembly selections. Production release still requires verified engineering rules.
Source descriptions and original filenames retain their original language.

LOCAL DATA
Uploads and saved reviews stay in data\uploads inside the extracted folder.
Each browser session has one active checklist. Keep your working folder if
you want to retain the uploaded files and saved reviews. Reopening an older
review from an upload archive is not supported; upload the PDF again.
The app is available only on your own computer, not published online.

TROUBLESHOOTING
- No browser window: open the localhost address shown in the command window.
- Python not found: install Python 3.11+ with its launcher and retry.
- Package installation fails: check internet access or ask IT about pip access.
- Another app uses port 8501: this launcher automatically tries ports up to 8510.
- Start from a writable local folder, not directly from an email attachment.

NEW: DERIVE AN ORDER-SPECIFIC BOM
After model validation click Derive order BOM, or select Generate order BOM
in BOM explorer. Enter the order reference, number of machines and reviewer.
Review every top-level assembly: Include retains its subtree; Exclude removes
it; Unresolved omits it and records a gap. Add technical notes to manual choices.
Confirm the configuration and PDF review, then enable generation.
The output is recalculated from master occurrences and current selections,
not copied from the supplied order BOM. Excel includes per-machine and order
quantities, position decisions, source evidence and outstanding checks.
This is an engineering draft, not a production release.

See docs/ORDER_BOM_DERIVATION.md for the modelling rules and limitations.
Two hypothetical drafts in examples/order_bom demonstrate an actual change
when the acoustic-signal option is selected (648 versus 650 positions).
These are deliberately not the real reference order and remain marked as
incomplete because full order requirements have not been confirmed.

PED UPLOAD / MODEL SWITCHING
The example examples/checklists/21001397_21-000508_21004536.pdf must identify
VS08PED (two doors, electric steam, utility room right). A new uploaded or
reviewed checklist resets all model views to its detected exact model.
The previous NED/IG12 supplied order is never reused as the PED default.
If no exact-model order BOM matches, Source BOMs shows the PED master scope;
use Generate order BOM to derive a new order-specific draft.

DIRECT OCL DERIVATION
After PDF extraction choose Derive order BOM from this checklist.
With an active checklist, BOM explorer opens Generate order BOM by default.
In the reference view, BOM source also offers Derive from uploaded OCL for
the matching model, even when no supplied order BOM exists. This runs the
order-derivation workflow; it is not a renamed master-BOM download.
