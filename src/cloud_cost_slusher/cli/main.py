"""CLI entry point."""

from datetime import datetime, timezone

import typer

from cloud_cost_slusher.adapters import GCPBigQueryCostRepository
from cloud_cost_slusher.domain import DateRange
from cloud_cost_slusher.use_cases import GetCostReportUseCase

app = typer.Typer(help="Cloud Cost Slusher - GCP cost optimization")


@app.callback(invoke_without_command=True)
def main(
    version: bool = typer.Option(False, "--version", "-v", help="Show version"),
) -> None:
    if version:
        from cloud_cost_slusher import __version__

        typer.echo(__version__)
        raise typer.Exit()


def _parse_period(period: str) -> DateRange:
    """Parse period string (YYYYMM or YYYYMM-YYYYMM or 7d/30d) into DateRange."""
    if period.endswith("d"):
        days = int(period[:-1])
        now = datetime.now(timezone.utc)
        end_month = f"{now.year}{now.month:02d}"
        if days <= 31:
            start_month = end_month
        else:
            if now.month == 1:
                start_month = f"{now.year - 1}12"
            else:
                start_month = f"{now.year}{now.month - 1:02d}"
        return DateRange(start=start_month, end=end_month)
    if "-" in period:
        start, end = period.split("-", 1)
        return DateRange(start=start.strip(), end=end.strip())
    return DateRange(start=period, end=period)


@app.command()
def report(
    period: str = typer.Option(
        default="7d",
        help="Period: YYYYMM, YYYYMM-YYYYMM, or 7d/30d",
    ),
    project: str = typer.Option(
        ...,
        envvar="GCP_BILLING_PROJECT",
        help="GCP project with BigQuery billing export",
    ),
    dataset: str = typer.Option(
        ...,
        envvar="GCP_BILLING_DATASET",
        help="BigQuery dataset for billing export",
    ),
    billing_account: str = typer.Option(
        ...,
        envvar="GCP_BILLING_ACCOUNT_ID",
        help="Billing account ID (e.g. 012345-6789AB-CDEF01)",
    ),
) -> None:
    """Show cost report for the given period."""
    date_range = _parse_period(period)
    repository = GCPBigQueryCostRepository(
        project_id=project,
        dataset_id=dataset,
        billing_account_id=billing_account,
    )
    use_case = GetCostReportUseCase(cost_repository=repository)
    cost_report = use_case.execute(date_range)

    typer.echo(f"\nCost Report: {date_range.start} — {date_range.end}")
    typer.echo(f"Total: ${cost_report.total_cost:,.2f} {cost_report.currency}\n")
    typer.echo("By service:")
    for sc in cost_report.service_costs:
        pct = (sc.cost / cost_report.total_cost * 100) if cost_report.total_cost else 0
        typer.echo(f"  {sc.service_name}: ${sc.cost:,.2f} ({pct:.1f}%)")
