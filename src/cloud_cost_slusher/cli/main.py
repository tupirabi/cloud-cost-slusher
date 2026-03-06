"""CLI entry point."""

import json
import typer

from cloud_cost_slusher.adapters import GCPBigQueryCostRepository
from cloud_cost_slusher.domain import CostReport, DateRange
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
    filter_project: str | None = typer.Option(
        None,
        "--filter-project",
        help="Filter costs to this GCP project ID only",
    ),
    output: str = typer.Option(
        "text",
        "--output",
        "-o",
        help="Output format: text or json",
    ),
) -> None:
    """Show cost report for the given period."""
    date_range = DateRange.from_period_string(period)
    repository = GCPBigQueryCostRepository(
        project_id=project,
        dataset_id=dataset,
        billing_account_id=billing_account,
    )
    use_case = GetCostReportUseCase(cost_repository=repository)
    cost_report = use_case.execute(date_range, project_id=filter_project)

    if output == "json":
        typer.echo(_format_json(cost_report))
    else:
        typer.echo(f"\nCost Report: {date_range.start} — {date_range.end}")
        typer.echo(f"Total: ${cost_report.total_cost:,.2f} {cost_report.currency}\n")
        typer.echo("By service:")
        for sc in cost_report.service_costs:
            pct = (
                (sc.cost / cost_report.total_cost * 100)
                if cost_report.total_cost
                else 0
            )
            typer.echo(f"  {sc.service_name}: ${sc.cost:,.2f} ({pct:.1f}%)")


def _format_json(report: CostReport) -> str:
    """Format cost report as JSON."""
    data = {
        "total_cost": float(report.total_cost),
        "currency": report.currency,
        "period_start": report.period_start,
        "period_end": report.period_end,
        "service_costs": [
            {"service_name": sc.service_name, "cost": float(sc.cost)}
            for sc in report.service_costs
        ],
    }
    return json.dumps(data, indent=2)
