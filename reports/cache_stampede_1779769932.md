# Incident Diagnosis Report: cache_stampede

**Generated**: 2026-05-26T12:32:12.157628
**Severity**: warning
**Service**: cache-service
**Host**: cache-service-1

## Alert Summary
Product cache hit ratio collapsed from 95% to 12%, causing DB stampede

## Findings (8 total)
- 🔵 **[alert_ingestion]** Alert received: Cache hit ratio dropped to 12%, DB under load
  Priority P1, service=cache-service, host=cache-service-1
  > Metric cache_hit_ratio_pct = 12 (threshold: 50)
- 🟠 **[log_analyzer]** 3 ERROR logs detected
  Most frequent error pattern: Too many concurrent DB queries for same key pattern
  > Too many concurrent DB queries for same key pattern
  > Too many concurrent DB queries for same key pattern
  > Too many concurrent DB queries for same key pattern
- 🟡 **[log_analyzer]** 12 WARNING logs detected
  Warning patterns suggest degraded service health.
  > Cache hit ratio dropped from 95% to 97%
  > Cache hit ratio dropped from 95% to 92%
  > Cache hit ratio dropped from 95% to 98%
- 🔴 **[metrics_analyzer]** Anomaly in db_connections_active
  Late-period avg 90.8 vs early avg 45.4 (100% increase). Peak: 100.0
  > Metric: db_connections_active, Avg: 54.5, Peak: 100.0
- 🟡 **[trace_analyzer]** 3 slow spans detected
  Elevated latency observed in distributed trace.
  > api-gateway: 3200ms
  > product-service: 3100ms
  > db-primary: 3050ms
- 🔵 **[diagnosis_coordinator]** Diagnosis coordination complete: 5 findings (2 high-severity)
  Coordinated analysis across log, metrics, and trace agents. Incident cache_stampede affects service cache-service.
  > Alert received: Cache hit ratio dropped to 12%, DB under load
  > 3 ERROR logs detected
  > 12 WARNING logs detected
- 🔴 **[root_cause_engine]** Root cause: database (confidence: 70%)
  Primary hypothesis is database-related failure in cache-service. Supported by 4 findings.
  > - [log_analyzer] 3 ERROR logs detected: Most frequent error pattern: Too many concurrent DB queries for same key pattern
  > - [log_analyzer] 12 WARNING logs detected: Warning patterns suggest degraded service health.
  > - [metrics_analyzer] Anomaly in db_connections_active: Late-period avg 90.8 vs early avg 45.4 (100% increase). Peak: 100.0
- 🔵 **[mitigation_executor]** Mitigation plan: Level L3 (low risk)
  2 actions planned. Auto-approved: all actions are reversible (rollback/restart/rate-limit).
  > restart_cache_service correct_ttl
  > add_ttl_jitter

## Root Cause Analysis
- **Primary Hypothesis**: database
- **Confidence**: 70%
- **Affected Service**: cache-service
- **Affected Host**: cache-service-1

## Mitigation Plan
- **Level**: L3
- **Risk**: low
- **Auto-execute**: True
- **Actions**:
  1. restart_cache_service correct_ttl
  1. add_ttl_jitter
- **Note**: Auto-approved: all actions are reversible (rollback/restart/rate-limit).

## Token Usage
| Agent | Tokens |
|-------|--------|
| alert_ingestion | 300,000 |
| log_analyzer | 300,000 |
| metrics_analyzer | 250,000 |
| trace_analyzer | 250,000 |
| diagnosis_coordinator | 500,000 |
| root_cause_engine | 500,000 |
| mitigation_executor | 300,000 |
| **Total** | **2,400,000** |
