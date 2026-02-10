#!/usr/bin/env python3
"""
Monitor Web Vitals and send alerts when performance degrades.
Suitable for running as a cron job or CI/CD pipeline.
"""

import sys
import os
from typing import List, Dict, Any

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sentry_webvitals import SentryWebVitalsClient


class PerformanceAlert:
    """Check for performance issues and generate alerts."""

    def __init__(self, client: SentryWebVitalsClient):
        self.client = client
        self.issues = []

    def check_critical_pages(
        self,
        project_id: int,
        critical_routes: List[str],
        stats_period: str = "24h"
    ):
        """
        Check if critical pages have performance issues.

        Args:
            project_id: Project ID
            critical_routes: List of critical transaction names
            stats_period: Time period to check
        """
        print(f"\n🔍 Checking {len(critical_routes)} critical pages...")

        for route in critical_routes:
            for metric in ['lcp', 'fcp', 'cls', 'ttfb', 'inp']:
                data = self.client.get_metric_for_transaction(
                    project_id=project_id,
                    transaction=route,
                    metric=metric,
                    stats_period=stats_period
                )

                if data:
                    self._evaluate_metric(route, metric, data)

    def _evaluate_metric(self, route: str, metric: str, data: Dict[str, Any]):
        """Evaluate if a metric is in poor range."""
        # Thresholds (poor range)
        thresholds = {
            'lcp': 4000,  # >4s is poor
            'fcp': 3000,  # >3s is poor
            'cls': 0.25,  # >0.25 is poor
            'ttfb': 1800, # >1.8s is poor
            'inp': 500    # >500ms is poor
        }

        value = data.get(f'p75(measurements.{metric})')
        if value is None:
            return

        threshold = thresholds.get(metric)
        if threshold and value > threshold:
            self.issues.append({
                'route': route,
                'metric': metric.upper(),
                'value': value,
                'threshold': threshold,
                'severity': 'CRITICAL' if value > threshold * 1.5 else 'WARNING'
            })

    def check_performance_score_drops(
        self,
        project_id: int,
        threshold: int = 50,
        stats_period: str = "24h"
    ):
        """
        Check for pages with performance scores below threshold.

        Args:
            project_id: Project ID
            threshold: Performance score threshold
            stats_period: Time period
        """
        print(f"\n📉 Checking for pages with score < {threshold}...")

        poor_pages = self.client.get_poor_performing_pages(
            project_id=project_id,
            stats_period=stats_period,
            threshold=threshold,
            limit=50
        )

        for page in poor_pages:
            score = page.get('performance_score(measurements.score.total)', 100)
            count = page.get('count()', 0)

            # Only alert on pages with significant traffic
            if count >= 10:
                self.issues.append({
                    'route': page.get('transaction', 'unknown'),
                    'metric': 'Performance Score',
                    'value': score,
                    'threshold': threshold,
                    'severity': 'CRITICAL' if score < 30 else 'WARNING',
                    'traffic': count
                })

    def generate_report(self) -> str:
        """Generate a text report of all issues."""
        if not self.issues:
            return "✓ No performance issues detected"

        report = []
        report.append("⚠️  PERFORMANCE ISSUES DETECTED\n")
        report.append("=" * 80)

        # Group by severity
        critical = [i for i in self.issues if i['severity'] == 'CRITICAL']
        warnings = [i for i in self.issues if i['severity'] == 'WARNING']

        if critical:
            report.append(f"\n🔴 CRITICAL ({len(critical)})")
            report.append("-" * 80)
            for issue in critical:
                route = issue['route'][:60]
                metric = issue['metric']
                value = issue['value']
                threshold = issue['threshold']

                if metric == 'CLS':
                    report.append(f"  {route}")
                    report.append(f"    {metric}: {value:.3f} (threshold: {threshold})")
                else:
                    report.append(f"  {route}")
                    report.append(f"    {metric}: {value:.0f}ms (threshold: {threshold}ms)")

        if warnings:
            report.append(f"\n⚠️  WARNINGS ({len(warnings)})")
            report.append("-" * 80)
            for issue in warnings:
                route = issue['route'][:60]
                metric = issue['metric']
                value = issue['value']

                if isinstance(value, float) and value < 1:
                    report.append(f"  {route}: {metric} = {value:.3f}")
                else:
                    report.append(f"  {route}: {metric} = {value:.0f}")

        report.append("\n" + "=" * 80)
        return "\n".join(report)

    def send_to_slack(self, webhook_url: str):
        """Send alert to Slack (requires requests library)."""
        import requests

        if not self.issues:
            return

        report = self.generate_report()
        payload = {
            "text": f"Sentry Web Vitals Alert",
            "blocks": [
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"```\n{report}\n```"
                    }
                }
            ]
        }

        requests.post(webhook_url, json=payload)


if __name__ == "__main__":
    auth_token = os.environ.get('SENTRY_AUTH_TOKEN')
    org_slug = os.environ.get('SENTRY_ORG', 'demo')
    project_id = int(os.environ.get('SENTRY_PROJECT_ID', '5808623'))
    slack_webhook = os.environ.get('SLACK_WEBHOOK_URL')

    if not auth_token:
        print("Error: Set SENTRY_AUTH_TOKEN environment variable")
        sys.exit(1)

    client = SentryWebVitalsClient(
        auth_token=auth_token,
        organization_slug=org_slug,
        region_url="https://us.sentry.io"
    )

    # Create alert checker
    alert = PerformanceAlert(client)

    # Check critical pages
    critical_routes = [
        '/checkout',
        '/products/:id',
        '/cart',
        '/search'
    ]
    alert.check_critical_pages(project_id, critical_routes, stats_period="24h")

    # Check for score drops
    alert.check_performance_score_drops(project_id, threshold=50, stats_period="24h")

    # Generate report
    report = alert.generate_report()
    print("\n" + report)

    # Send to Slack if webhook is configured
    if slack_webhook and alert.issues:
        print("\n📨 Sending alert to Slack...")
        alert.send_to_slack(slack_webhook)

    # Exit with error code if critical issues found
    critical_count = len([i for i in alert.issues if i['severity'] == 'CRITICAL'])
    sys.exit(1 if critical_count > 0 else 0)
