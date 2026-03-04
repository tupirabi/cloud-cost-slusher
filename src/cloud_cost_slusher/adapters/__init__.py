"""Adapters - implementations of ports (external integrations)."""

from cloud_cost_slusher.adapters.gcp_bigquery_cost_repository import GCPBigQueryCostRepository

__all__ = ["GCPBigQueryCostRepository"]
