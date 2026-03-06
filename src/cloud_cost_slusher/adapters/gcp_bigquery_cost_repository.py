"""GCP BigQuery adapter for billing export data."""

from decimal import Decimal

from google.cloud import bigquery

from cloud_cost_slusher.domain import (
    CostReport,
    DateRange,
    ProjectCost,
    ProjectCostReport,
    ServiceCost,
)
from cloud_cost_slusher.ports import CostRepository


class GCPBigQueryCostRepository(CostRepository):
    """Fetches cost data from GCP BigQuery billing export."""

    def __init__(
        self,
        project_id: str,
        dataset_id: str,
        billing_account_id: str,
        *,
        client: bigquery.Client | None = None,
    ) -> None:
        self._project_id = project_id
        self._dataset_id = dataset_id
        self._billing_account_id = billing_account_id.replace("-", "")
        self._client = client or bigquery.Client(project=project_id)
        self._table_id = f"gcp_billing_export_v1_{self._billing_account_id}"

    def _full_table_name(self) -> str:
        return f"{self._project_id}.{self._dataset_id}.{self._table_id}"

    def get_cost_report(
        self, date_range: DateRange, *, project_id: str | None = None
    ) -> CostReport:
        """Query BigQuery billing export and return aggregated cost report."""
        project_filter = (
            " AND project.id = @project_id" if project_id else ""
        )
        query = f"""
        SELECT
            COALESCE(service.description, 'Unknown') AS service_name,
            SUM(CAST(cost AS NUMERIC))
                + SUM(IFNULL((SELECT SUM(CAST(c.amount AS NUMERIC))
                    FROM UNNEST(credits) AS c), 0)) AS net_cost
        FROM `{self._full_table_name()}`
        WHERE invoice.month >= @start_month
          AND invoice.month <= @end_month
          {project_filter}
        GROUP BY service_name
        ORDER BY net_cost DESC
        """
        params: list[bigquery.ScalarQueryParameter] = [
            bigquery.ScalarQueryParameter("start_month", "STRING", date_range.start),
            bigquery.ScalarQueryParameter("end_month", "STRING", date_range.end),
        ]
        if project_id:
            params.append(
                bigquery.ScalarQueryParameter("project_id", "STRING", project_id)
            )
        job_config = bigquery.QueryJobConfig(query_parameters=params)
        results = self._client.query(query, job_config=job_config).result()

        service_costs: list[ServiceCost] = []
        total = Decimal("0")

        for row in results:
            cost = Decimal(str(row.net_cost))
            service_costs.append(ServiceCost(service_name=row.service_name, cost=cost))
            total += cost

        return CostReport(
            total_cost=total,
            service_costs=tuple(service_costs),
            period_start=date_range.start,
            period_end=date_range.end,
        )

    def get_cost_by_project(self, date_range: DateRange) -> ProjectCostReport:
        """Query BigQuery billing export and return cost aggregated by project."""
        query = f"""
        SELECT
            COALESCE(project.id, 'Unknown') AS project_id,
            SUM(CAST(cost AS NUMERIC))
                + SUM(IFNULL((SELECT SUM(CAST(c.amount AS NUMERIC))
                    FROM UNNEST(credits) AS c), 0)) AS net_cost
        FROM `{self._full_table_name()}`
        WHERE invoice.month >= @start_month
          AND invoice.month <= @end_month
        GROUP BY project_id
        ORDER BY net_cost DESC
        """
        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter(
                    "start_month", "STRING", date_range.start
                ),
                bigquery.ScalarQueryParameter(
                    "end_month", "STRING", date_range.end
                ),
            ]
        )
        results = self._client.query(query, job_config=job_config).result()

        project_costs: list[ProjectCost] = []
        total = Decimal("0")

        for row in results:
            cost = Decimal(str(row.net_cost))
            project_costs.append(
                ProjectCost(project_id=row.project_id, cost=cost)
            )
            total += cost

        return ProjectCostReport(
            total_cost=total,
            project_costs=tuple(project_costs),
            period_start=date_range.start,
            period_end=date_range.end,
        )
