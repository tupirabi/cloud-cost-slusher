add # Cloud Cost Slusher

GCP cost optimization tool with clean architecture. Fetches billing data from BigQuery export and provides cost reports.

## Setup

1. Enable [BigQuery billing export](https://cloud.google.com/billing/docs/how-to/export-data-bigquery) for your GCP billing account.
2. Install: `pip install -e ".[dev]"`
3. Run: `slusher report --project YOUR_PROJECT --dataset YOUR_DATASET --billing-account YOUR_BILLING_ACCOUNT_ID`

## Development

```bash
pytest
```
