"""CLI entry point."""

import json
from decimal import Decimal

import typer

from cloud_cost_slusher.adapters import GCPBigQueryCostRepository
from cloud_cost_slusher.domain import (
    CostReport,
    DateRange,
    ProjectCost,
    ProjectCostReport,
    ServiceCost,
)
from cloud_cost_slusher.use_cases import GetCostReportUseCase, GetProjectCostReportUseCase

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
    top: int | None = typer.Option(
        None,
        "--top",
        "-n",
        help="Show only top N services by cost",
    ),
    min_cost: float | None = typer.Option(
        None,
        "--min-cost",
        help="Hide services/projects below this cost (e.g. 10 for $10)",
    ),
    by: str = typer.Option(
        "service",
        "--by",
        help="Breakdown by: service or project",
    ),
) -> None:
    """Show cost report for the given period."""
    if by not in ("service", "project"):
        raise typer.BadParameter(
            f"--by must be 'service' or 'project', got '{by}'"
        )

    date_range = DateRange.from_period_string(period)
    repository = GCPBigQueryCostRepository(
        project_id=project,
        dataset_id=dataset,
        billing_account_id=billing_account,
    )

    if by == "project":
        use_case = GetProjectCostReportUseCase(cost_repository=repository)
        project_report = use_case.execute(date_range)

        if filter_project:
            filtered_costs = tuple(
                pc for pc in project_report.project_costs
                if pc.project_id == filter_project
            )
            project_report = ProjectCostReport(
                total_cost=sum(
                    (pc.cost for pc in filtered_costs), Decimal("0")
                ),
                project_costs=filtered_costs,
                period_start=project_report.period_start,
                period_end=project_report.period_end,
                currency=project_report.currency,
            )

        if min_cost is not None:
            if min_cost < 0:
                raise typer.BadParameter("--min-cost must be >= 0")
            project_report = project_report.filter_by_min_cost(
                Decimal(str(min_cost))
            )

        if output not in ("text", "json"):
            raise typer.BadParameter(
                f"--output must be 'text' or 'json', got '{output}'"
            )

        project_costs = project_report.project_costs
        if top is not None:
            if top < 1:
                raise typer.BadParameter("--top must be >= 1")
            project_costs = project_costs[:top]

        if output == "json":
            typer.echo(_format_project_json(project_report, project_costs))
        else:
            typer.echo(
                f"\nCost Report (by project): {date_range.start} — {date_range.end}"
            )
            typer.echo(
                f"Total: ${project_report.total_cost:,.2f} "
                f"{project_report.currency}\n"
            )
            typer.echo("By project:")
            for pc in project_costs:
                pct = (
                    (pc.cost / project_report.total_cost * 100)
                    if project_report.total_cost
                    else 0
                )
                typer.echo(f"  {pc.project_id}: ${pc.cost:,.2f} ({pct:.1f}%)")
        return

    cost_report_use_case = GetCostReportUseCase(cost_repository=repository)
    cost_report = cost_report_use_case.execute(
        date_range, project_id=filter_project
    )

    if min_cost is not None:
        if min_cost < 0:
            raise typer.BadParameter("--min-cost must be >= 0")
        cost_report = cost_report.filter_by_min_cost(Decimal(str(min_cost)))

    if output not in ("text", "json"):
        raise typer.BadParameter(
            f"--output must be 'text' or 'json', got '{output}'"
        )

    service_costs = cost_report.service_costs
    if top is not None:
        if top < 1:
            raise typer.BadParameter("--top must be >= 1")
        service_costs = service_costs[:top]

    if output == "json":
        typer.echo(_format_json(cost_report, service_costs))
    else:
        typer.echo(f"\nCost Report: {date_range.start} — {date_range.end}")
        typer.echo(f"Total: ${cost_report.total_cost:,.2f} {cost_report.currency}\n")
        typer.echo("By service:")
        for sc in service_costs:
            pct = (
                (sc.cost / cost_report.total_cost * 100)
                if cost_report.total_cost
                else 0
            )
            typer.echo(f"  {sc.service_name}: ${sc.cost:,.2f} ({pct:.1f}%)")


def _format_json(
    report: CostReport,
    service_costs: tuple[ServiceCost, ...] | None = None,
) -> str:
    """Format cost report as JSON."""
    costs = service_costs if service_costs is not None else report.service_costs
    data = {
        "total_cost": float(report.total_cost),
        "currency": report.currency,
        "period_start": report.period_start,
        "period_end": report.period_end,
        "service_costs": [
            {"service_name": sc.service_name, "cost": float(sc.cost)}
            for sc in costs
        ],
    }
    return json.dumps(data, indent=2)


def _format_project_json(
    report: ProjectCostReport,
    project_costs: tuple[ProjectCost, ...] | None = None,
) -> str:
    """Format project cost report as JSON."""
    costs = (
        project_costs
        if project_costs is not None
        else report.project_costs
    )
    data = {
        "total_cost": float(report.total_cost),
        "currency": report.currency,
        "period_start": report.period_start,
        "period_end": report.period_end,
        "project_costs": [
            {"project_id": pc.project_id, "cost": float(pc.cost)}
            for pc in costs
        ],
    }
    return json.dumps(data, indent=2)
