# Cloud Cost Slusher

GCP cost optimization tool with clean architecture. Fetches billing data from BigQuery export and provides cost reports.

## Setup

1. Enable [BigQuery billing export](https://cloud.google.com/billing/docs/how-to/export-data-bigquery) for your GCP billing account.
2. Install: `uv sync --all-extras`
3. Install hooks: `make install-hooks` (requires [lefthook](https://github.com/evilmartians/lefthook))
4. Copy `.env.example` to `.env` and fill in your GCP config (or pass via CLI flags).
5. Run: `slusher report --project YOUR_PROJECT --dataset YOUR_DATASET --billing-account YOUR_BILLING_ACCOUNT_ID` (add `--by project` for project breakdown; add `--filter-project PROJECT_ID` to limit costs to one project; add `--output json` for machine-readable output; add `--top N` to show only top N items; add `--min-cost 10` to hide items below $10)

## Development

```bash
make install      # install deps
make install-hooks  # install lefthook git hooks
make lint         # ruff check
make format      # ruff format
make typecheck   # mypy
make test        # pytest
make check       # lint + typecheck + test
```
