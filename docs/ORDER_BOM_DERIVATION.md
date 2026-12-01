# Order-specific VS08 BOM derivation

The three-page navigation is retained. From **Model validation**, choose
**Derive order BOM**. Alternatively open **BOM explorer** and switch to
**Generate order BOM**. The existing supplied BOMs remain under **Source BOMs**.

## Inputs and selection model

Upload and review a checklist first. The exact model must match its door count,
steam mode and utility side. Enter an explicit order/draft reference, number of
machines, and reviewer. Review the top-level assembly table:

- **Include** retains the entire occurrence subtree.
- **Exclude** removes the entire occurrence subtree.
- **Unresolved** omits the subtree and records a concrete open check.

Known source-description links propose decisions for acoustic signal, alarm
contacts, steam-quality pipework, automatic air detection, rear/side paneling,
polishing and the additional 7-inch HMI. These links are modelling proposals,
not approved engineering mappings. Actual master material and description must
match the explicit link. A Selected/Not selected checklist field drives its
proposal. Unknown or missing choices are never treated as Not selected.

Branches without a source group and without an option-kit code are proposed
structural base branches. Every proposal requires review for the current order.
Other branches remain unresolved. Manual decisions and changes to suggestions
require technical notes. No global rules are approved or modified by this review.

Mandatory checks require exactly one vessel and electrical-installation branch.
Internal-generator modes require generator selection; direct-steam-only mode
cannot include an internal generator. Source groups are not treated as universally
exclusive: the supplied PED standard itself contains multiple generator branches.
The selected generator combination still needs technical confirmation. Optional
operator-panel alternatives are checked for multiple simultaneous selections.

Selected options with no positional mapping remain explicit gaps even when the
reviewer marks the entire PDF as reviewed. The acknowledgement does not invent
component mappings for unsupported options.

## Output and quantities

Enable **Generate order BOM from the current decisions**. The engine uses only
the exact-model master and current order inputs. Supplied order BOMs and historical
material frequency are not inputs to generation.

Every resulting position carries the order reference, original occurrence and
parent, source local quantity, quantity per machine, whole-order quantity, unit,
and source row. Per-machine quantities multiply local quantities along the parent
chain. Whole-order quantities additionally multiply by the number of machines.
Repeated material codes remain separate installation occurrences. Assembly and
child quantities must not be added together as a flat procurement total.

The root local quantity is explicitly normalized to one machine. Signed/invalid
quantities remain visible, are not netted, and have no purported physical order
quantity. Their descendants also remain quantitatively unresolved. A source
hierarchy error blocks generation rather than fabricating parent relationships.

## Status and audit

- **BLOCKED**: invalid identity/hierarchy, missing order, invalid order quantity,
  conflicting base configuration, or missing named confirmation. No order BOM
  download is offered.
- **INCOMPLETE_DRAFT**: a partial order-specific result with unresolved selections,
  requirements, option mappings or quantities. Gaps remain in the workbook.
- **ENGINEERING_DRAFT**: the configured selections pass the implemented checks.
  This is not a production release or independently proven completeness.

Excel exports include the derived order BOM, every branch decision, an audit of
included/excluded source occurrences, effective configuration, original versus
reviewed checklist values, review notes, source hashes and open checks. Configuration
IDs bind the master, rule revision, checklist/review snapshot, order quantity,
reviewer and decisions. Changing current inputs recalculates the result. Changes
to the saved checklist reset the review acknowledgements.

**Save this order BOM snapshot** stores a frozen workbook and JSON under
`data/uploads/order_boms/<configuration hash>/`. These snapshots are excluded
from handover ZIPs.

## Demonstration

`python tools/create_order_bom_demo.py` creates two clearly hypothetical VS08NES
order drafts for two machines, with and without the acoustic signal. The scenario
uses explicit demonstration assembly assumptions and remains marked incomplete
because full order requirements are not confirmed. It is not a reconstruction or
validation of reference order 26000398. The new drafts have 648 and 650 positions,
respectively, proving a real conditional subtree change; the supplied order has
636 positions and is not used by the derivation engine.

VS080 codes remain blocked pending confirmed semantics. Options not covered by
the explicit proposals, quantity adjustments, technical revisions and independent
expected-BOM comparison still need engineering modelling and verification.
