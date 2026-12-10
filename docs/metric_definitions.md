# Metric definitions and interpretation

All measures below are calculated from synthetic claim records and are intended to demonstrate metric design. They are not industry benchmarks.

| Metric | Definition | Important caveat |
|---|---|---|
| Denial rate | Initially denied claims divided by adjudicated claims (`paid` + `denied`) | Pending claims are excluded from the denominator |
| First-pass payment rate | Initially paid claims divided by adjudicated claims | This simplified measure does not model partial payments or corrected resubmissions |
| Denied billed charges | Sum of billed charges for initially denied claims | Billed charges are not expected reimbursement, collectible revenue, or realized loss |
| Appeal overturn rate | Overturned appeals divided by completed appeals (`overturned` + `upheld`) | Pending appeals are excluded |
| Open A/R balance | Sum of `open_balance` at the fixed snapshot date | The generator assigns balances using simplified synthetic rules |
| A/R aging | Open balances grouped by days since submission: 0-30, 31-60, 61-90, and 91+ | Age is not days since adjudication; no real contractual deadlines are represented |

## Analysis cautions

- Compare payers only after checking volume, service mix, and denominator maturity.
- The synthetic relationships are programmed into the generator and cannot support causal conclusions.
- A denial reason's association with a larger open balance does not prove that the reason caused the balance.
- Real operational recommendations require validated source data, local definitions, and stakeholder review.
