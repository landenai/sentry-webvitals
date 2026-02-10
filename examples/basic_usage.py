#!/usr/bin/env python3
"""
Basic usage example for Sentry Web Vitals API.

Before running:
1. Get your API token from https://sentry.io/settings/account/api/auth-tokens/
2. Find your project ID from the Sentry project settings URL
3. Set environment variables or update the values below
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sentry_webvitals import SentryWebVitalsClient, print_results_table


def main():
    # Configuration - replace with your values or set environment variables
    auth_token = os.environ.get('SENTRY_AUTH_TOKEN', 'YOUR_TOKEN_HERE')
    org_slug = os.environ.get('SENTRY_ORG', 'your-org')
    project_id = int(os.environ.get('SENTRY_PROJECT_ID', '12345'))
    region_url = os.environ.get('SENTRY_REGION_URL', 'https://us.sentry.io')

    # Validate configuration
    if auth_token == 'YOUR_TOKEN_HERE':
        print("❌ Error: Please set your SENTRY_AUTH_TOKEN")
        print("\nTo get your token:")
        print("1. Visit https://sentry.io/settings/account/api/auth-tokens/")
        print("2. Create a new token with 'event:read' scope")
        print("3. Set environment variable: export SENTRY_AUTH_TOKEN='your-token'")
        sys.exit(1)

    # Initialize client
    print(f"🔗 Connecting to {org_slug} (Project: {project_id})")
    client = SentryWebVitalsClient(
        auth_token=auth_token,
        organization_slug=org_slug,
        region_url=region_url
    )

    try:
        # Example 1: Get top optimization opportunities
        print("\n" + "="*80)
        print("📊 TOP 10 OPTIMIZATION OPPORTUNITIES")
        print("="*80)
        print("Pages ranked by opportunity score = (100 - score) × traffic")
        print("Focus on these for maximum performance impact\n")

        opportunities = client.get_optimization_opportunities(
            project_id=project_id,
            stats_period="7d",
            limit=10
        )

        if opportunities:
            print_results_table(opportunities, "High-Impact Pages")
        else:
            print("ℹ️  No data found. Make sure:")
            print("   - Your project has Web Vitals instrumented")
            print("   - There's traffic in the last 7 days")
            print("   - Project ID is correct")

        # Example 2: Get poor performing pages
        print("\n" + "="*80)
        print("⚠️  POOR PERFORMING PAGES (Score < 50)")
        print("="*80)
        print("These pages need immediate attention\n")

        poor_pages = client.get_poor_performing_pages(
            project_id=project_id,
            stats_period="7d",
            threshold=50,
            limit=10
        )

        if poor_pages:
            print_results_table(poor_pages, "Pages Needing Attention")
        else:
            print("✅ Great! No pages with poor performance scores")

        # Example 3: Get specific metric for a transaction
        print("\n" + "="*80)
        print("🔍 SPECIFIC PAGE ANALYSIS")
        print("="*80)

        # Get first transaction from results
        if opportunities:
            transaction = opportunities[0].get('transaction')
            print(f"Analyzing: {transaction}\n")

            for metric in ['lcp', 'fcp', 'cls', 'inp']:
                data = client.get_metric_for_transaction(
                    project_id=project_id,
                    transaction=transaction,
                    metric=metric,
                    stats_period="7d"
                )

                if data:
                    value = data.get(f'p75(measurements.{metric})')
                    scores = data.get(f'count_scores(measurements.score.{metric})', {})

                    if metric == 'cls':
                        print(f"{metric.upper()}: {value:.3f}")
                    else:
                        print(f"{metric.upper()}: {value:.0f}ms")

                    if scores:
                        good = scores.get('good', 0)
                        meh = scores.get('meh', 0)
                        poor = scores.get('poor', 0)
                        total = good + meh + poor
                        if total > 0:
                            good_pct = (good / total) * 100
                            meh_pct = (meh / total) * 100
                            poor_pct = (poor / total) * 100
                            print(f"   ✓ Good: {good_pct:.0f}%  ⚠ Meh: {meh_pct:.0f}%  ✗ Poor: {poor_pct:.0f}%")

                    print()

        print("\n✅ Analysis complete!")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("- Check your auth token is valid")
        print("- Verify the project ID is correct")
        print("- Ensure token has 'event:read' scope")
        sys.exit(1)


if __name__ == "__main__":
    main()
