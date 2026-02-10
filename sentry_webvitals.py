#!/usr/bin/env python3
"""
Sentry Web Vitals API Client

A Python client for querying Sentry's undocumented Web Vitals API.
"""

import requests
from typing import Dict, List, Optional, Union, Any
from dataclasses import dataclass, field


@dataclass
class WebVitalsQuery:
    """Configuration for a Web Vitals API query."""

    project_id: int
    stats_period: str = "7d"
    fields: List[str] = field(default_factory=lambda: [
        "project.id",
        "project",
        "transaction",
        "p75(measurements.lcp)",
        "p75(measurements.fcp)",
        "p75(measurements.cls)",
        "p75(measurements.ttfb)",
        "p75(measurements.inp)",
        "opportunity_score(measurements.score.total)",
        "performance_score(measurements.score.total)",
        "count()",
    ])
    query: Optional[str] = None
    sort: str = "-opportunity_score(measurements.score.total)"
    per_page: int = 25
    page: int = 1
    sampling: str = "NORMAL"


class SentryWebVitalsClient:
    """Client for Sentry Web Vitals API."""

    def __init__(
        self,
        auth_token: str,
        organization_slug: str,
        region_url: str = "https://us.sentry.io"
    ):
        """
        Initialize the Web Vitals client.

        Args:
            auth_token: Sentry API authentication token
            organization_slug: Organization slug (e.g., 'my-org')
            region_url: Sentry region URL (default: https://us.sentry.io)
        """
        self.auth_token = auth_token
        self.organization_slug = organization_slug
        self.region_url = region_url.rstrip('/')
        self.base_url = f"{self.region_url}/api/0/organizations/{organization_slug}/events/"

    def _make_request(
        self,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Make a request to the Web Vitals API.

        Args:
            params: Query parameters

        Returns:
            API response as dictionary

        Raises:
            requests.HTTPError: If the request fails
        """
        headers = {
            'Authorization': f'Bearer {self.auth_token}',
            'Content-Type': 'application/json'
        }

        response = requests.get(
            self.base_url,
            params=params,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()
        return response.json()

    def query(
        self,
        query_config: WebVitalsQuery
    ) -> Dict[str, Any]:
        """
        Execute a Web Vitals query.

        Args:
            query_config: Query configuration

        Returns:
            API response containing data and metadata
        """
        params = {
            'dataset': 'spans',
            'field': query_config.fields,
            'project': query_config.project_id,
            'statsPeriod': query_config.stats_period,
            'sort': query_config.sort,
            'per_page': query_config.per_page,
            'page': query_config.page,
            'sampling': query_config.sampling,
        }

        if query_config.query:
            params['query'] = query_config.query

        return self._make_request(params)

    def get_optimization_opportunities(
        self,
        project_id: int,
        stats_period: str = "7d",
        limit: int = 10,
        include_scores: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Get pages with the highest optimization opportunity.

        Opportunity score = (100 - performance_score) × count()
        Higher values indicate poor performance with high traffic.

        Args:
            project_id: Project ID
            stats_period: Time period (e.g., '7d', '30d')
            limit: Number of results to return
            include_scores: Include detailed score distributions

        Returns:
            List of pages sorted by opportunity score (descending)
        """
        fields = [
            "transaction",
            "p75(measurements.lcp)",
            "p75(measurements.fcp)",
            "p75(measurements.cls)",
            "p75(measurements.ttfb)",
            "p75(measurements.inp)",
            "opportunity_score(measurements.score.total)",
            "performance_score(measurements.score.total)",
            "count()",
        ]

        if include_scores:
            fields.extend([
                "count_scores(measurements.score.lcp)",
                "count_scores(measurements.score.fcp)",
                "count_scores(measurements.score.cls)",
                "count_scores(measurements.score.ttfb)",
                "count_scores(measurements.score.inp)",
                "count_scores(measurements.score.total)",
            ])

        query_config = WebVitalsQuery(
            project_id=project_id,
            stats_period=stats_period,
            fields=fields,
            query="span.op:pageload avg(measurements.score.total):>=0",
            sort="-opportunity_score(measurements.score.total)",
            per_page=limit
        )

        result = self.query(query_config)
        return result.get('data', [])

    def get_poor_performing_pages(
        self,
        project_id: int,
        stats_period: str = "7d",
        threshold: int = 50,
        limit: int = 25
    ) -> List[Dict[str, Any]]:
        """
        Get pages with performance scores below a threshold.

        Args:
            project_id: Project ID
            stats_period: Time period
            threshold: Performance score threshold (default: 50)
            limit: Number of results

        Returns:
            List of poor performing pages
        """
        query_config = WebVitalsQuery(
            project_id=project_id,
            stats_period=stats_period,
            query=f"span.op:pageload avg(measurements.score.total):<{threshold}",
            sort="-count()",
            per_page=limit
        )

        result = self.query(query_config)
        return result.get('data', [])

    def get_metric_for_transaction(
        self,
        project_id: int,
        transaction: str,
        metric: str = "lcp",
        stats_period: str = "30d"
    ) -> Optional[Dict[str, Any]]:
        """
        Get a specific Web Vital metric for a transaction.

        Args:
            project_id: Project ID
            transaction: Transaction name (e.g., '/products/:id')
            metric: Metric name ('lcp', 'fcp', 'cls', 'ttfb', 'inp')
            stats_period: Time period

        Returns:
            Metric data or None if not found
        """
        fields = [
            "transaction",
            f"p75(measurements.{metric})",
            f"count_scores(measurements.score.{metric})",
            "count()",
        ]

        query_config = WebVitalsQuery(
            project_id=project_id,
            stats_period=stats_period,
            fields=fields,
            query=f"span.op:pageload transaction:{transaction}",
            per_page=1
        )

        result = self.query(query_config)
        data = result.get('data', [])
        return data[0] if data else None

    def get_all_pages_summary(
        self,
        project_id: int,
        stats_period: str = "7d"
    ) -> List[Dict[str, Any]]:
        """
        Get a summary of all pages with Web Vitals data.

        Args:
            project_id: Project ID
            stats_period: Time period

        Returns:
            List of all pages with performance metrics
        """
        all_pages = []
        page = 1
        per_page = 100

        while True:
            query_config = WebVitalsQuery(
                project_id=project_id,
                stats_period=stats_period,
                query="span.op:pageload avg(measurements.score.total):>=0",
                per_page=per_page,
                page=page
            )

            result = self.query(query_config)
            data = result.get('data', [])

            if not data:
                break

            all_pages.extend(data)

            # Check if there are more pages
            if len(data) < per_page:
                break

            page += 1

        return all_pages

    def get_interactions_performance(
        self,
        project_id: int,
        stats_period: str = "7d",
        limit: int = 25
    ) -> List[Dict[str, Any]]:
        """
        Get INP (Interaction to Next Paint) data for user interactions.

        Args:
            project_id: Project ID
            stats_period: Time period
            limit: Number of results

        Returns:
            List of interactions with INP metrics
        """
        fields = [
            "transaction",
            "p75(measurements.inp)",
            "count_scores(measurements.score.inp)",
            "count()",
        ]

        query_config = WebVitalsQuery(
            project_id=project_id,
            stats_period=stats_period,
            fields=fields,
            query="span.op:[ui.interaction.click,ui.interaction.hover,ui.interaction.drag,ui.interaction.press]",
            sort="-p75(measurements.inp)",
            per_page=limit
        )

        result = self.query(query_config)
        return result.get('data', [])


def format_duration(ms: Optional[float]) -> str:
    """Format duration in milliseconds to human-readable string."""
    if ms is None:
        return "N/A"
    if ms < 1000:
        return f"{ms:.0f}ms"
    return f"{ms/1000:.2f}s"


def format_cls(cls: Optional[float]) -> str:
    """Format CLS score."""
    if cls is None:
        return "N/A"
    return f"{cls:.3f}"


def format_score(score: Optional[float]) -> str:
    """Format performance score with color indicator."""
    if score is None:
        return "N/A"

    score_int = int(score)
    if score_int >= 90:
        return f"✓ {score_int} (Good)"
    elif score_int >= 50:
        return f"⚠ {score_int} (Needs Improvement)"
    else:
        return f"✗ {score_int} (Poor)"


def print_results_table(results: List[Dict[str, Any]], title: str = "Results"):
    """Print results in a formatted table."""
    if not results:
        print(f"\n{title}: No data found")
        return

    print(f"\n{title}")
    print("=" * 120)
    print(f"{'Transaction':<50} {'LCP':<12} {'FCP':<12} {'CLS':<10} {'Score':<25} {'Count':<8}")
    print("-" * 120)

    for row in results:
        transaction = row.get('transaction', 'N/A')[:48]
        lcp = format_duration(row.get('p75(measurements.lcp)'))
        fcp = format_duration(row.get('p75(measurements.fcp)'))
        cls = format_cls(row.get('p75(measurements.cls)'))
        score = format_score(row.get('performance_score(measurements.score.total)'))
        count = row.get('count()', 0)

        print(f"{transaction:<50} {lcp:<12} {fcp:<12} {cls:<10} {score:<25} {count:<8}")


if __name__ == "__main__":
    import sys
    import os

    # Example usage
    auth_token = os.environ.get('SENTRY_AUTH_TOKEN')
    org_slug = os.environ.get('SENTRY_ORG', 'demo')
    project_id = int(os.environ.get('SENTRY_PROJECT_ID', '5808623'))

    if not auth_token:
        print("Error: Set SENTRY_AUTH_TOKEN environment variable")
        sys.exit(1)

    # Initialize client
    client = SentryWebVitalsClient(
        auth_token=auth_token,
        organization_slug=org_slug,
        region_url="https://us.sentry.io"
    )

    # Get optimization opportunities
    print("\n🎯 Top Optimization Opportunities (7 days)")
    opportunities = client.get_optimization_opportunities(
        project_id=project_id,
        stats_period="7d",
        limit=10
    )
    print_results_table(opportunities, "High-Impact Pages to Optimize")

    # Get poor performing pages
    print("\n⚠️  Poor Performing Pages (Score < 50)")
    poor_pages = client.get_poor_performing_pages(
        project_id=project_id,
        stats_period="7d",
        threshold=50,
        limit=10
    )
    print_results_table(poor_pages, "Pages Needing Immediate Attention")
