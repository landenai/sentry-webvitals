# Quick Start Guide

## Installation

```bash
pip install -r requirements.txt
```

## Get Your API Token

1. Go to https://sentry.io/settings/account/api/auth-tokens/
2. Create a new token with `event:read` scope
3. Copy the token

## Basic Usage

### Set Environment Variables

```bash
export SENTRY_AUTH_TOKEN="your-token-here"
export SENTRY_ORG="your-org-slug"
export SENTRY_PROJECT_ID="your-project-id"
```

### Run Examples

#### 1. View Top Optimization Opportunities

```bash
python sentry_webvitals.py
```

This shows:
- Top 10 pages with highest optimization opportunity
- Pages with performance scores < 50

#### 2. Export to CSV

```bash
python examples/export_to_csv.py 7d my_export.csv
```

Export Web Vitals data for the last 7 days to CSV.

#### 3. Performance Monitoring

```bash
python examples/performance_alert.py
```

Check for performance regressions and optionally send alerts to Slack.

## Python Code Example

```python
from sentry_webvitals import SentryWebVitalsClient

# Initialize client
client = SentryWebVitalsClient(
    auth_token="YOUR_TOKEN",
    organization_slug="your-org",
    region_url="https://us.sentry.io"  # or https://eu.sentry.io
)

# Get optimization opportunities
opportunities = client.get_optimization_opportunities(
    project_id=12345,
    stats_period="7d",
    limit=10
)

# Print results
for page in opportunities:
    print(f"Page: {page['transaction']}")
    print(f"  Score: {page['performance_score(measurements.score.total)']}")
    print(f"  LCP: {page['p75(measurements.lcp)']}ms")
    print(f"  Views: {page['count()']}")
    print()
```

## Find Your Project ID

### Method 1: From URL
When viewing your project in Sentry, the URL looks like:
```
https://sentry.io/organizations/my-org/projects/my-project/?project=123456
```
The number after `project=` is your project ID.

### Method 2: Via API
```bash
curl -X GET "https://sentry.io/api/0/projects/YOUR_ORG/YOUR_PROJECT_SLUG/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  | jq '.id'
```

## Common Queries

### Pages with Poor LCP (>2.5s)
```python
from sentry_webvitals import WebVitalsQuery

query = WebVitalsQuery(
    project_id=12345,
    stats_period="7d",
    fields=["transaction", "p75(measurements.lcp)", "count()"],
    query="span.op:pageload p75(measurements.lcp):>2500",
    sort="-count()"
)

results = client.query(query)
```

### Pages with High CLS (>0.1)
```python
query = WebVitalsQuery(
    project_id=12345,
    stats_period="7d",
    fields=["transaction", "p75(measurements.cls)", "count()"],
    query="span.op:pageload p75(measurements.cls):>0.1",
    sort="-p75(measurements.cls)"
)
```

### All Page Loads in Last 24 Hours
```python
all_pages = client.get_all_pages_summary(
    project_id=12345,
    stats_period="24h"
)
```

## Scheduling with Cron

Run daily performance check at 9 AM:

```cron
0 9 * * * cd /path/to/sentry-webvitals-api && python examples/performance_alert.py
```

## Integration with CI/CD

### GitHub Actions Example

```yaml
name: Performance Check

on:
  schedule:
    - cron: '0 */6 * * *'  # Every 6 hours
  workflow_dispatch:

jobs:
  check-performance:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.9'

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Run performance check
        env:
          SENTRY_AUTH_TOKEN: ${{ secrets.SENTRY_AUTH_TOKEN }}
          SENTRY_ORG: 'your-org'
          SENTRY_PROJECT_ID: '12345'
          SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK }}
        run: python examples/performance_alert.py
```

## Troubleshooting

### "401 Unauthorized"
- Check your auth token is correct
- Verify token has `event:read` scope
- Ensure token hasn't expired

### "No data found"
- Verify your project has Web Vitals instrumented
- Check the project ID is correct
- Try a longer time period (e.g., `30d` instead of `24h`)

### "Rate limit exceeded"
- Sentry has API rate limits
- Add delays between requests
- Reduce query frequency

## Next Steps

- Read the [full API documentation](README.md)
- Explore [example scripts](examples/)
- Run the [test suite](test_api.py)
