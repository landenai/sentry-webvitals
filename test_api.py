#!/usr/bin/env python3
"""
Test script to verify Sentry Web Vitals API functionality.
Uses the demo organization for testing.

Set environment variables before running:
  export SENTRY_AUTH_TOKEN="your-token-here"
  export SENTRY_ORG="demo"
  export SENTRY_PROJECT_ID="5808623"
"""

import json
import sys
import os
from sentry_webvitals import SentryWebVitalsClient, WebVitalsQuery


def get_token():
    """Get auth token from environment variable."""
    token = os.environ.get('SENTRY_AUTH_TOKEN')
    if not token:
        print("Error: SENTRY_AUTH_TOKEN environment variable not set")
        print("\nTo run tests:")
        print("  export SENTRY_AUTH_TOKEN='your-token-here'")
        print("  export SENTRY_ORG='demo'")
        print("  export SENTRY_PROJECT_ID='5808623'")
        sys.exit(1)
    return token


def test_basic_query():
    """Test basic API query."""
    print("\n" + "="*80)
    print("TEST 1: Basic Query")
    print("="*80)

    token = get_token()

    client = SentryWebVitalsClient(
        auth_token=token,
        organization_slug="demo",
        region_url="https://us.sentry.io"
    )

    query = WebVitalsQuery(
        project_id=5808623,
        stats_period="24h",
        fields=[
            "transaction",
            "p75(measurements.lcp)",
            "performance_score(measurements.score.total)",
            "count()"
        ],
        query="span.op:pageload avg(measurements.score.total):>=0",
        per_page=5
    )

    try:
        result = client.query(query)
        print("\n✓ Query successful!")
        print(f"  Returned {len(result.get('data', []))} results")
        print(f"  Fields: {list(result.get('meta', {}).get('fields', {}).keys())}")
        return True
    except Exception as e:
        print(f"\n✗ Query failed: {e}")
        return False


def test_optimization_opportunities():
    """Test getting optimization opportunities."""
    print("\n" + "="*80)
    print("TEST 2: Optimization Opportunities")
    print("="*80)

    token = get_token()

    client = SentryWebVitalsClient(
        auth_token=token,
        organization_slug="demo",
        region_url="https://us.sentry.io"
    )

    try:
        results = client.get_optimization_opportunities(
            project_id=5808623,
            stats_period="24h",
            limit=3
        )

        print(f"\n✓ Got {len(results)} optimization opportunities")

        if results:
            print("\nTop 3 Pages to Optimize:")
            for i, page in enumerate(results, 1):
                print(f"\n  {i}. {page.get('transaction', 'Unknown')}")
                print(f"     Opportunity Score: {page.get('opportunity_score(measurements.score.total)', 'N/A')}")
                print(f"     Performance Score: {page.get('performance_score(measurements.score.total)', 'N/A')}")
                print(f"     Page Views: {page.get('count()', 'N/A')}")
                print(f"     LCP: {page.get('p75(measurements.lcp)', 'N/A')}ms")

        return True
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        return False


def test_poor_performing_pages():
    """Test getting poor performing pages."""
    print("\n" + "="*80)
    print("TEST 3: Poor Performing Pages")
    print("="*80)

    token = get_token()

    client = SentryWebVitalsClient(
        auth_token=token,
        organization_slug="demo",
        region_url="https://us.sentry.io"
    )

    try:
        results = client.get_poor_performing_pages(
            project_id=5808623,
            stats_period="24h",
            threshold=50,
            limit=3
        )

        print(f"\n✓ Got {len(results)} poor performing pages (score < 50)")

        if results:
            print("\nPages Needing Attention:")
            for i, page in enumerate(results, 1):
                print(f"\n  {i}. {page.get('transaction', 'Unknown')}")
                print(f"     Performance Score: {page.get('performance_score(measurements.score.total)', 'N/A')}")
        else:
            print("\n  No pages with score < 50 (all pages performing well!)")

        return True
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        return False


def test_with_score_details():
    """Test getting detailed score distributions."""
    print("\n" + "="*80)
    print("TEST 4: Detailed Score Distributions")
    print("="*80)

    token = get_token()

    client = SentryWebVitalsClient(
        auth_token=token,
        organization_slug="demo",
        region_url="https://us.sentry.io"
    )

    try:
        results = client.get_optimization_opportunities(
            project_id=5808623,
            stats_period="24h",
            limit=1,
            include_scores=True
        )

        if results:
            page = results[0]
            print(f"\n✓ Got score distributions for: {page.get('transaction')}")

            print("\nScore Distributions:")
            for metric in ['lcp', 'fcp', 'cls', 'ttfb', 'inp', 'total']:
                scores = page.get(f'count_scores(measurements.score.{metric})')
                if scores:
                    print(f"\n  {metric.upper()}:")
                    print(f"    Good: {scores.get('good', 0)}")
                    print(f"    Needs Improvement: {scores.get('meh', 0)}")
                    print(f"    Poor: {scores.get('poor', 0)}")

        return True
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        return False


def test_response_structure():
    """Test and document the full response structure."""
    print("\n" + "="*80)
    print("TEST 5: Response Structure Documentation")
    print("="*80)

    token = get_token()

    client = SentryWebVitalsClient(
        auth_token=token,
        organization_slug="demo",
        region_url="https://us.sentry.io"
    )

    query = WebVitalsQuery(
        project_id=5808623,
        stats_period="24h",
        per_page=1
    )

    try:
        result = client.query(query)

        print("\n✓ Full response structure:")
        print("\nTop-level keys:")
        for key in result.keys():
            print(f"  - {key}")

        print("\nMeta fields:")
        meta = result.get('meta', {})
        print(f"  Fields: {len(meta.get('fields', {}))} fields defined")
        print(f"  Units: {len(meta.get('units', {}))} units defined")

        print("\nSample data record:")
        if result.get('data'):
            sample = result['data'][0]
            print(json.dumps(sample, indent=2))

        # Save full response for documentation
        with open('/tmp/sentry_webvitals_response_sample.json', 'w') as f:
            json.dump(result, f, indent=2)
        print("\n✓ Full response saved to /tmp/sentry_webvitals_response_sample.json")

        return True
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        return False


if __name__ == "__main__":
    print("\n" + "="*80)
    print("SENTRY WEB VITALS API TEST SUITE")
    print("="*80)

    tests = [
        ("Basic Query", test_basic_query),
        ("Optimization Opportunities", test_optimization_opportunities),
        ("Poor Performing Pages", test_poor_performing_pages),
        ("Score Details", test_with_score_details),
        ("Response Structure", test_response_structure),
    ]

    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            print(f"\n✗ {name} crashed: {e}")
            results[name] = False

    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)

    passed = sum(1 for r in results.values() if r)
    total = len(results)

    for name, passed_test in results.items():
        status = "✓ PASS" if passed_test else "✗ FAIL"
        print(f"{status:8} {name}")

    print(f"\nResult: {passed}/{total} tests passed")

    if passed == total:
        print("\n✓ All tests passed! API is working correctly.")
        sys.exit(0)
    else:
        print(f"\n✗ {total - passed} test(s) failed.")
        sys.exit(1)
