# Healthcare Revenue Cycle Analytics

A reproducible operational analytics project for exploring claim denials, first-pass payment, appeals, and open accounts receivable (A/R). All included records are synthetic; they do not represent patients, providers, payers, or real financial performance.

## Executive summary

The included 5,000-claim demo dataset can be regenerated with a fixed seed. The analysis reports:

- Initial denial and first-pass payment rates among adjudicated claims
- Denied billed charges, clearly distinguished from collectible revenue
- Appeal overturn rate among completed appeals
- Open A/R balance and aging buckets for unresolved claims
- Payer and denial-reason comparisons to help prioritize investigation

Run the analysis to generate the current results and a static dashboard:

```bash
make all
```

The generated dashboard is written to `reports/dashboard.html` and is published
as the [live GitHub Pages dashboard](https://ruqsmohammed03-rgb.github.io/healthcare-revenue-cycle-analytics/reports/dashboard.html).

## Example findings

For the included seed-42 snapshot, 4,564 claims were adjudicated: the denial rate was 15.07%, first-pass payment was 84.93%, and 857 claims had an open balance of $3.34 million. Of that open balance, $1.65 million was in the 91+ day bucket. Medicaid had the highest synthetic denial rate (19.53% across 1,019 adjudicated claims), while authorization denials had the largest open balance by reason ($428,875.53).

These are outputs of the generator's assumptions, not healthcare benchmarks. They suggest what an analyst might investigate in a real dataset—such as the oldest open claims or authorization workflows—but do not prove root cause or recoverability.

## Quick start

Requirements: Python 3.10 or later. No third-party Python packages are needed.

```bash
make generate
make analyze
make test
```

To reproduce the included dataset explicitly:

```bash
PYTHONPATH=src python scripts/generate_data.py \
  --claims 5000 --seed 42 --as-of-date 2026-12-10
PYTHONPATH=src python scripts/analyze.py \
  --input data/claims.csv --as-of-date 2026-12-10
```

## Data and methods

The generator creates claim-level records with payer, service line, submitted date, initial adjudication status, denial reason, appeal status, billed and allowed amounts, and current open balance. The snapshot date is fixed for reproducibility. See [data/README.md](data/README.md) for the data dictionary and [docs/metric_definitions.md](docs/metric_definitions.md) for metric definitions and caveats.

The Python analysis loads the CSV into an in-memory SQLite database and runs the queries in `sql/`. The same SQL can be used with a SQLite database containing the documented schema.

## Project structure

| Path | Purpose |
|---|---|
| `scripts/generate_data.py` | Generate the reproducible synthetic claims file |
| `scripts/analyze.py` | Run metrics and render the dashboard |
| `src/revenue_cycle/` | Data generation, SQL-backed analysis, and HTML reporting |
| `sql/` | Schema and reusable operational metric queries |
| `tests/` | Checks for metric definitions, data behavior, and query execution |
| `docs/metric_definitions.md` | Denominators, assumptions, and limitations |

## Interpretation

The sample is designed to demonstrate an auditable workflow, not to make claims about real healthcare organizations. Rates depend on the synthetic assumptions in the generator. A high denial rate or open balance should prompt investigation; this analysis alone does not establish a cause or prove that an intervention will improve collections.

## Author

Created and maintained by [ruqsmohammed03-rgb](https://github.com/ruqsmohammed03-rgb).
