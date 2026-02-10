#!/usr/bin/env python3
"""
Export Web Vitals data to CSV for analysis in Excel, Google Sheets, etc.
"""

import sys
import os
import csv
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sentry_webvitals import SentryWebVitalsClient


def export_to_csv(
    client: SentryWebVitalsClient,
    project_id: int,
    stats_period: str = "7d",
    output_file: str = "webvitals_export.csv"
):
    """
    Export Web Vitals data to CSV.

    Args:
        client: Sentry Web Vitals client
        project_id: Project ID
        stats_period: Time period
        output_file: Output CSV filename
    """
    print(f"Fetching Web Vitals data for project {project_id} ({stats_period})...")

    # Get all pages
    pages = client.get_all_pages_summary(
        project_id=project_id,
        stats_period=stats_period
    )

    if not pages:
        print("No data found!")
        return

    print(f"Found {len(pages)} pages with Web Vitals data")

    # Define CSV columns
    columns = [
        'transaction',
        'performance_score',
        'opportunity_score',
        'count',
        'lcp_p75_ms',
        'fcp_p75_ms',
        'cls_p75',
        'ttfb_p75_ms',
        'inp_p75_ms',
        'export_date',
        'period'
    ]

    # Write to CSV
    with open(output_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()

        for page in pages:
            row = {
                'transaction': page.get('transaction', ''),
                'performance_score': page.get('performance_score(measurements.score.total)', ''),
                'opportunity_score': page.get('opportunity_score(measurements.score.total)', ''),
                'count': page.get('count()', ''),
                'lcp_p75_ms': page.get('p75(measurements.lcp)', ''),
                'fcp_p75_ms': page.get('p75(measurements.fcp)', ''),
                'cls_p75': page.get('p75(measurements.cls)', ''),
                'ttfb_p75_ms': page.get('p75(measurements.ttfb)', ''),
                'inp_p75_ms': page.get('p75(measurements.inp)', ''),
                'export_date': datetime.now().isoformat(),
                'period': stats_period
            }
            writer.writerow(row)

    print(f"\n✓ Exported to {output_file}")


if __name__ == "__main__":
    auth_token = os.environ.get('SENTRY_AUTH_TOKEN')
    org_slug = os.environ.get('SENTRY_ORG', 'demo')
    project_id = int(os.environ.get('SENTRY_PROJECT_ID', '5808623'))
    stats_period = sys.argv[1] if len(sys.argv) > 1 else '7d'
    output_file = sys.argv[2] if len(sys.argv) > 2 else f'webvitals_{stats_period}.csv'

    if not auth_token:
        print("Error: Set SENTRY_AUTH_TOKEN environment variable")
        sys.exit(1)

    client = SentryWebVitalsClient(
        auth_token=auth_token,
        organization_slug=org_slug,
        region_url="https://us.sentry.io"
    )

    export_to_csv(client, project_id, stats_period, output_file)
