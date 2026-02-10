# Sentry Web Vitals API Documentation

> **⚠️ UNOFFICIAL DOCUMENTATION**
> This API endpoint is used internally by the Sentry UI but is not officially documented. Use at your own risk as the API structure may change without notice.

## Overview

The Sentry Web Vitals API allows you to programmatically retrieve Core Web Vitals performance data, including:
- **LCP** (Largest Contentful Paint)
- **FCP** (First Contentful Paint)
- **CLS** (Cumulative Layout Shift)
- **TTFB** (Time to First Byte)
- **INP** (Interaction to Next Paint)
- **Performance Scores** (Google's Web Vitals scoring)
- **Opportunity Scores** (Sentry's optimization priority scoring)

This endpoint powers the "Web Vitals" page in Sentry's Insights section.

## Endpoint

```
GET https://{region}.sentry.io/api/0/organizations/{organization_slug}/events/
```

**Region URLs:**
- US: `https://us.sentry.io`
- EU: `https://eu.sentry.io`
- Self-hosted: Your Sentry instance URL

## Authentication

Requires a Sentry API token with `event:read` scope.

```http
Authorization: Bearer YOUR_AUTH_TOKEN
```

## Required Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset` | string | Must be `"spans"` for Web Vitals data |
| `field` | array[string] | Fields to return (see Field Reference below) |
| `project` | integer | Project ID to query |
| `statsPeriod` | string | Time range (e.g., `24h`, `7d`, `14d`, `30d`, `90d`) |

## Optional Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | string | - | Filter query (see Query Syntax below) |
| `sort` | string | - | Sort field with `-` prefix for descending |
| `per_page` | integer | 10 | Results per page (max: 100) |
| `page` | integer | 1 | Page number for pagination |
| `referrer` | string | - | Internal tracking identifier |
| `sampling` | string | `NORMAL` | Sampling mode (`NORMAL` or `LOW`) |

## Field Reference

### Core Web Vitals (p75 percentiles)

```
p75(measurements.lcp)    # Largest Contentful Paint (ms)
p75(measurements.fcp)    # First Contentful Paint (ms)
p75(measurements.cls)    # Cumulative Layout Shift (score)
p75(measurements.ttfb)   # Time to First Byte (ms)
p75(measurements.inp)    # Interaction to Next Paint (ms)
```

### Performance Scores

```
performance_score(measurements.score.total)    # Overall performance score (0-100)
count_scores(measurements.score.lcp)          # LCP score distribution
count_scores(measurements.score.fcp)          # FCP score distribution
count_scores(measurements.score.cls)          # CLS score distribution
count_scores(measurements.score.ttfb)         # TTFB score distribution
count_scores(measurements.score.inp)          # INP score distribution
count_scores(measurements.score.total)        # Total score distribution
```

### Opportunity Score

```
opportunity_score(measurements.score.total)    # Optimization priority (weighted)
```

**Opportunity Score Formula:**
`(100 - performance_score) × count()` - Higher values indicate pages with poor performance AND high traffic (best optimization targets).

### Metadata Fields

```
project.id      # Project ID
project         # Project slug
transaction     # Transaction name (page/route)
count()         # Number of pageload events
```

## Query Syntax

The `query` parameter uses Sentry's search syntax. Common filters for Web Vitals:

### Filter by Span Operations

```
span.op:[pageload,ui.webvital.lcp,ui.webvital.cls,ui.interaction.click]
```

**Available span operations:**
- `pageload` - Full page loads
- `ui.webvital.lcp` - LCP measurements
- `ui.webvital.fcp` - FCP measurements
- `ui.webvital.cls` - CLS measurements
- `ui.webvital.fid` - FID measurements (deprecated, use INP)
- `ui.webvital.ttfb` - TTFB measurements
- `ui.interaction.click` - Click interactions
- `ui.interaction.hover` - Hover interactions
- `ui.interaction.drag` - Drag interactions
- `ui.interaction.press` - Press interactions

### Filter by Performance Score

```
avg(measurements.score.total):>=0              # All pages with scores
avg(measurements.score.total):<50              # Poor performance
avg(measurements.score.total):[50 TO 90]       # Needs improvement
avg(measurements.score.total):>=90             # Good performance
```

### Filter by Specific Metrics

```
p75(measurements.lcp):>2500                    # Poor LCP (>2.5s)
p75(measurements.cls):>0.1                     # Poor CLS (>0.1)
p75(measurements.inp):>200                     # Poor INP (>200ms)
```

### Combined Filters

```
span.op:pageload avg(measurements.score.total):<50 transaction:/checkout/*
```

## Response Format

```json
{
  "data": [
    {
      "project.id": "5808623",
      "project": "demo-project",
      "transaction": "/products/:id",
      "p75(measurements.lcp)": 2345.67,
      "p75(measurements.fcp)": 1234.56,
      "p75(measurements.cls)": 0.05,
      "p75(measurements.ttfb)": 456.78,
      "p75(measurements.inp)": 123.45,
      "performance_score(measurements.score.total)": 72,
      "opportunity_score(measurements.score.total)": 2800,
      "count()": 100,
      "count_scores(measurements.score.lcp)": {
        "good": 65,
        "meh": 25,
        "poor": 10
      },
      "count_scores(measurements.score.fcp)": {
        "good": 80,
        "meh": 15,
        "poor": 5
      },
      "count_scores(measurements.score.cls)": {
        "good": 90,
        "meh": 8,
        "poor": 2
      },
      "count_scores(measurements.score.ttfb)": {
        "good": 70,
        "meh": 20,
        "poor": 10
      },
      "count_scores(measurements.score.inp)": {
        "good": 85,
        "meh": 10,
        "poor": 5
      },
      "count_scores(measurements.score.total)": {
        "good": 60,
        "meh": 30,
        "poor": 10
      }
    }
  ],
  "meta": {
    "fields": {
      "project.id": "string",
      "project": "string",
      "transaction": "string",
      "p75(measurements.lcp)": "duration",
      "p75(measurements.fcp)": "duration",
      "p75(measurements.cls)": "number",
      "p75(measurements.ttfb)": "duration",
      "p75(measurements.inp)": "duration",
      "performance_score(measurements.score.total)": "number",
      "opportunity_score(measurements.score.total)": "number",
      "count()": "integer"
    },
    "units": {
      "p75(measurements.lcp)": "millisecond",
      "p75(measurements.fcp)": "millisecond",
      "p75(measurements.cls)": null,
      "p75(measurements.ttfb)": "millisecond",
      "p75(measurements.inp)": "millisecond"
    }
  }
}
```

## Performance Score Thresholds

Google's Web Vitals thresholds used by Sentry:

| Metric | Good | Needs Improvement | Poor |
|--------|------|-------------------|------|
| **LCP** | ≤2.5s | 2.5s - 4.0s | >4.0s |
| **FCP** | ≤1.8s | 1.8s - 3.0s | >3.0s |
| **CLS** | ≤0.1 | 0.1 - 0.25 | >0.25 |
| **TTFB** | ≤800ms | 800ms - 1.8s | >1.8s |
| **INP** | ≤200ms | 200ms - 500ms | >500ms |

**Overall Performance Score:**
- **Good**: ≥90
- **Needs Improvement**: 50-89
- **Poor**: <50

## Example Requests

### 1. Get Top 10 Pages by Opportunity Score

```bash
curl -X GET 'https://us.sentry.io/api/0/organizations/YOUR_ORG/events/' \
  -H 'Authorization: Bearer YOUR_TOKEN' \
  -G \
  --data-urlencode 'dataset=spans' \
  --data-urlencode 'field=transaction' \
  --data-urlencode 'field=p75(measurements.lcp)' \
  --data-urlencode 'field=p75(measurements.fcp)' \
  --data-urlencode 'field=p75(measurements.cls)' \
  --data-urlencode 'field=performance_score(measurements.score.total)' \
  --data-urlencode 'field=opportunity_score(measurements.score.total)' \
  --data-urlencode 'field=count()' \
  --data-urlencode 'project=YOUR_PROJECT_ID' \
  --data-urlencode 'query=span.op:pageload avg(measurements.score.total):>=0' \
  --data-urlencode 'sort=-opportunity_score(measurements.score.total)' \
  --data-urlencode 'per_page=10' \
  --data-urlencode 'statsPeriod=7d'
```

### 2. Get Pages with Poor Performance (Score < 50)

```bash
curl -X GET 'https://us.sentry.io/api/0/organizations/YOUR_ORG/events/' \
  -H 'Authorization: Bearer YOUR_TOKEN' \
  -G \
  --data-urlencode 'dataset=spans' \
  --data-urlencode 'field=transaction' \
  --data-urlencode 'field=performance_score(measurements.score.total)' \
  --data-urlencode 'field=p75(measurements.lcp)' \
  --data-urlencode 'field=count()' \
  --data-urlencode 'project=YOUR_PROJECT_ID' \
  --data-urlencode 'query=span.op:pageload avg(measurements.score.total):<50' \
  --data-urlencode 'statsPeriod=24h'
```

### 3. Get LCP Data for Specific Route

```bash
curl -X GET 'https://us.sentry.io/api/0/organizations/YOUR_ORG/events/' \
  -H 'Authorization: Bearer YOUR_TOKEN' \
  -G \
  --data-urlencode 'dataset=spans' \
  --data-urlencode 'field=p75(measurements.lcp)' \
  --data-urlencode 'field=count_scores(measurements.score.lcp)' \
  --data-urlencode 'project=YOUR_PROJECT_ID' \
  --data-urlencode 'query=span.op:pageload transaction:/checkout' \
  --data-urlencode 'statsPeriod=30d'
```

## Python Client

See [`sentry_webvitals.py`](./sentry_webvitals.py) for a complete Python client library.

Quick example:

```python
from sentry_webvitals import SentryWebVitalsClient

client = SentryWebVitalsClient(
    auth_token="YOUR_TOKEN",
    organization_slug="your-org",
    region_url="https://us.sentry.io"
)

# Get top optimization opportunities
results = client.get_optimization_opportunities(
    project_id=12345,
    stats_period="7d",
    limit=10
)

for page in results:
    print(f"{page['transaction']}: {page['opportunity_score']} (score: {page['performance_score']})")
```

## Use Cases

### 1. **Performance Monitoring Dashboard**
Export Web Vitals data to your BI tool (Looker, Tableau, etc.) for custom dashboards.

### 2. **Automated Performance Alerts**
Set up cron jobs to alert when critical pages drop below performance thresholds.

### 3. **CI/CD Performance Gates**
Block deployments if Web Vitals regress beyond acceptable thresholds.

### 4. **Prioritized Optimization Roadmap**
Use opportunity scores to prioritize which pages to optimize first.

### 5. **Executive Reporting**
Generate weekly/monthly reports on overall site performance trends.

## Limitations

- ⚠️ **Unofficial API**: May change without notice
- 📊 **Data Availability**: Only available for projects with Web Vitals instrumented
- ⏱️ **Rate Limits**: Subject to Sentry's standard API rate limits
- 📅 **Retention**: Data retention follows your Sentry plan limits
- 🔍 **Sampling**: High-volume projects may have sampled data

## Related Resources

- [Sentry Web Vitals Documentation](https://docs.sentry.io/product/performance/web-vitals/)
- [Google's Web Vitals](https://web.dev/vitals/)
- [Sentry Events API (Official)](https://docs.sentry.io/api/discover/query-discover-events-in-table-format/)

## Contributing

Found an issue or improvement? Please open an issue or pull request.

## License

MIT License - See [LICENSE](./LICENSE) file for details.

---

**Disclaimer**: This is reverse-engineered documentation of an internal Sentry API. It is not affiliated with or endorsed by Sentry. Use at your own risk.
