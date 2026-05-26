"""Simulated log, metrics, trace, and alert data generators."""

import random
import time
random.seed(42)  # Deterministic output for reproducible benchmarks


from datetime import datetime, timedelta

# ---- Log Simulator ----

LOG_TEMPLATES = {
    "cpu_spike": [
        {"level": "INFO", "msg": "Request processed in 45ms", "service": "api-gateway"},
        {"level": "WARN", "msg": "High CPU usage detected on worker-{n}: {pct}%", "service": "worker"},
        {"level": "ERROR", "msg": "Health check timeout on /health endpoint", "service": "api-gateway"},
        {"level": "WARN", "msg": "Thread pool nearing capacity: {n}/{max_n}", "service": "worker"},
        {"level": "INFO", "msg": "Deployment v2.4.{ver} rolled out to production", "service": "deployer"},
    ],
    "memory_leak": [
        {"level": "INFO", "msg": "GC pause: {n}ms (young gen)", "service": "app-server"},
        {"level": "WARN", "msg": "Heap usage at {pct}% ({used}MB / {max}MB)", "service": "app-server"},
        {"level": "ERROR", "msg": "java.lang.OutOfMemoryError: Java heap space", "service": "app-server"},
        {"level": "WARN", "msg": "Full GC taking longer than expected: {n}ms", "service": "app-server"},
        {"level": "INFO", "msg": "Session cache size: {n} entries", "service": "app-server"},
    ],
    "db_pool_exhaustion": [
        {"level": "WARN", "msg": "Connection pool exhausted: {active}/{max} active", "service": "data-service"},
        {"level": "ERROR", "msg": "Cannot acquire connection from pool within {n}ms", "service": "data-service"},
        {"level": "WARN", "msg": "Slow query detected: {duration}ms - SELECT * FROM orders WHERE ...", "service": "data-service"},
        {"level": "INFO", "msg": "Connection pool stats: idle={idle}, active={active}, pending={pending}", "service": "data-service"},
    ],
    "downstream_timeout": [
        {"level": "ERROR", "msg": "Upstream request timeout after {n}ms: GET /api/payments", "service": "order-service"},
        {"level": "WARN", "msg": "Circuit breaker half-open for payment-service", "service": "order-service"},
        {"level": "ERROR", "msg": "Connection refused: payment-service:8080", "service": "order-service"},
        {"level": "INFO", "msg": "Retry attempt {n}/3 failed for payment-service", "service": "order-service"},
    ],
    "disk_full": [
        {"level": "WARN", "msg": "Disk usage at {pct}% on /data partition", "service": "file-service"},
        {"level": "ERROR", "msg": "No space left on device: /data/logs/app.log", "service": "file-service"},
        {"level": "ERROR", "msg": "Failed to write checkpoint: disk full", "service": "file-service"},
        {"level": "INFO", "msg": "Log rotation skipped: insufficient space", "service": "file-service"},
    ],
    "config_change": [
        {"level": "INFO", "msg": "Config reload triggered by /v1/config webhook", "service": "config-manager"},
        {"level": "ERROR", "msg": "Invalid config value for 'db.pool.size': expected int, got 'zero'", "service": "config-manager"},
        {"level": "ERROR", "msg": "Failed to initialize connection pool with config db.pool.size=zero", "service": "data-service"},
        {"level": "WARN", "msg": "Falling back to default config values", "service": "data-service"},
    ],
    "slow_query": [
        {"level": "WARN", "msg": "Slow query ({duration}ms): SELECT o.*, i.* FROM orders o JOIN items i ON ...", "service": "data-service"},
        {"level": "WARN", "msg": "Missing index detected on orders.status column", "service": "data-service"},
        {"level": "INFO", "msg": "Query cache hit ratio dropped to {pct}%", "service": "data-service"},
    ],
    "network_partition": [
        {"level": "ERROR", "msg": "Connection timeout to service-discovery:8500 after {n}ms", "service": "all"},
        {"level": "WARN", "msg": "Heartbeat missed for node worker-{n}, marking as suspect", "service": "cluster-manager"},
        {"level": "ERROR", "msg": "Split-brain detected: 2 leaders claimed for partition orders-{n}", "service": "cluster-manager"},
        {"level": "WARN", "msg": "Network partition suspected between zone-a and zone-b", "service": "cluster-manager"},
    ],
    "cache_stampede": [
        {"level": "INFO", "msg": "Cache miss for key: hot_product_{id}", "service": "cache-service"},
        {"level": "WARN", "msg": "Cache hit ratio dropped from 95% to {pct}%", "service": "cache-service"},
        {"level": "ERROR", "msg": "Too many concurrent DB queries for same key pattern", "service": "cache-service"},
        {"level": "WARN", "msg": "Redis connection pool at {pct}% capacity", "service": "cache-service"},
    ],
    "thread_deadlock": [
        {"level": "WARN", "msg": "Thread pool-{n}-thread-{m} blocked for {duration}ms", "service": "worker"},
        {"level": "ERROR", "msg": "Possible deadlock detected: thread-1 waiting for lock held by thread-2", "service": "worker"},
        {"level": "WARN", "msg": "Thread dump shows 4 BLOCKED threads in pool", "service": "worker"},
        {"level": "ERROR", "msg": "Request queue depth exceeded threshold: {n}", "service": "api-gateway"},
    ],
}

def generate_logs(scenario: str, count: int = 20) -> list[dict]:
    """Generate simulated log entries for a given fault scenario."""
    templates = LOG_TEMPLATES.get(scenario, LOG_TEMPLATES["cpu_spike"])
    base_time = datetime.now() - timedelta(minutes=30)
    logs = []
    for i in range(count):
        tmpl = random.choice(templates)
        msg = tmpl["msg"].format(
            n=random.randint(1, 32), m=random.randint(1, 8),
            pct=random.randint(80, 99), max_n=100,
            used=random.randint(800, 2048), max=2048,
            active=random.randint(18, 20), idle=random.randint(0, 2),
            pending=random.randint(5, 50), duration=random.randint(2000, 30000),
            ver=random.randint(1, 9), id=random.randint(100, 999),
        )
        logs.append({
            "timestamp": (base_time + timedelta(seconds=i * random.randint(30, 120))).isoformat(),
            "level": tmpl["level"],
            "service": tmpl.get("service", "unknown"),
            "message": msg,
        })
    return logs

# ---- Metrics Simulator ----

def generate_metrics(scenario: str, points: int = 60) -> dict[str, list[dict]]:
    """Generate simulated time-series metrics for a fault scenario."""
    base_time = datetime.now() - timedelta(minutes=30)
    interval = 30  # seconds

    metrics = {}

    if scenario == "cpu_spike":
        metrics["cpu_usage_pct"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": 15 + (70 if i > points // 2 else random.randint(0, 10)) + random.randint(-5, 5),
             "host": "worker-3"}
            for i in range(points)
        ]
    elif scenario == "memory_leak":
        metrics["heap_used_mb"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": min(2048, 400 + i * 28 + random.randint(-20, 20)),
             "host": "app-server-1"}
            for i in range(points)
        ]
        metrics["gc_pause_ms"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": 50 + (200 if i > points * 0.7 else 0) + random.randint(0, 50),
             "host": "app-server-1"}
            for i in range(points)
        ]
    elif scenario == "db_pool_exhaustion":
        metrics["db_pool_active"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": min(20, 5 + i * 0.3 + random.randint(-1, 1)),
             "host": "data-service"}
            for i in range(points)
        ]
        metrics["db_query_duration_ms"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": 50 + (500 if i > points * 0.4 else 0) + random.randint(-50, 100),
             "host": "data-service"}
            for i in range(points)
        ]
    elif scenario == "downstream_timeout":
        metrics["upstream_latency_ms"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": 100 + (5000 if i > points * 0.5 else random.randint(-50, 200)),
             "endpoint": "payment-service"}
            for i in range(points)
        ]
        metrics["error_rate_pct"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": 1 + (80 if i > points * 0.5 else random.randint(0, 3)),
             "endpoint": "payment-service"}
            for i in range(points)
        ]
    elif scenario == "disk_full":
        metrics["disk_usage_pct"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": min(100, 60 + i * 0.7 + random.randint(-1, 1)),
             "mount": "/data"}
            for i in range(points)
        ]
    elif scenario == "config_change":
        metrics["error_count"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": (50 if i > points * 0.3 else 0) + random.randint(-5, 10),
             "service": "data-service"}
            for i in range(points)
        ]
    elif scenario == "slow_query":
        metrics["db_query_duration_ms"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": 50 + (2000 if i > points * 0.2 else random.randint(0, 100)),
             "query": "orders_join"}
            for i in range(points)
        ]
        metrics["db_rows_scanned"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": 1000 + (500000 if i > points * 0.2 else random.randint(0, 10000)),
             "query": "orders_join"}
            for i in range(points)
        ]
    elif scenario == "network_partition":
        metrics["packet_loss_pct"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": (60 if i > points * 0.3 else random.randint(0, 2)),
             "zone": "zone-a"}
            for i in range(points)
        ]
    elif scenario == "cache_stampede":
        metrics["cache_hit_ratio_pct"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": max(5, 95 - i * 1.5 + random.randint(-3, 3)),
             "cache": "product-cache"}
            for i in range(points)
        ]
        metrics["db_connections_active"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": min(100, 10 + i * 1.5 + random.randint(-5, 5)),
             "host": "db-primary"}
            for i in range(points)
        ]
    elif scenario == "thread_deadlock":
        metrics["thread_pool_blocked"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": (8 if i > points * 0.4 else random.randint(0, 2)),
             "pool": "worker-pool"}
            for i in range(points)
        ]
        metrics["request_queue_depth"] = [
            {"ts": (base_time + timedelta(seconds=i * interval)).isoformat(),
             "value": min(500, i * 8 + random.randint(-10, 20)),
             "endpoint": "api-gateway"}
            for i in range(points)
        ]

    return metrics

# ---- Trace Simulator ----

TRACE_TEMPLATES = {
    "downstream_timeout": {
        "trace_id": "abc123def456",
        "spans": [
            {"service": "api-gateway", "operation": "POST /orders", "duration_ms": 5230, "status": "error"},
            {"service": "order-service", "operation": "create_order", "duration_ms": 5120, "status": "error"},
            {"service": "order-service", "operation": "validate_inventory", "duration_ms": 45, "status": "ok"},
            {"service": "payment-service", "operation": "process_payment", "duration_ms": 5001, "status": "timeout"},
            {"service": "payment-service", "operation": "db_lookup", "duration_ms": 4980, "status": "timeout"},
        ],
        "bottleneck": "payment-service",
    },
    "cache_stampede": {
        "trace_id": "def789ghi012",
        "spans": [
            {"service": "api-gateway", "operation": "GET /products/hot", "duration_ms": 3200, "status": "ok"},
            {"service": "product-service", "operation": "get_product", "duration_ms": 3100, "status": "ok"},
            {"service": "cache-service", "operation": "cache_get", "duration_ms": 5, "status": "miss"},
            {"service": "db-primary", "operation": "SELECT product", "duration_ms": 3050, "status": "ok"},
        ],
        "bottleneck": "db-primary (cache miss)",
    },
}

def generate_traces(scenario: str) -> list[dict]:
    """Generate simulated distributed trace data."""
    if scenario in TRACE_TEMPLATES:
        return [TRACE_TEMPLATES[scenario]]
    return [{"trace_id": f"trace_{scenario}_001", "spans": [], "bottleneck": "unknown"}]

# ---- Alert Simulator ----

ALERT_TEMPLATES = {
    "cpu_spike": {
        "id": "INC-001",
        "severity": "critical",
        "title": "CPU usage > 90% on worker-3",
        "service": "worker",
        "host": "worker-3",
        "metric": "cpu_usage_pct",
        "threshold": 90,
        "current_value": 94.5,
        "fired_at": datetime.now().isoformat(),
        "summary": "Worker-3 CPU usage spiked to 94.5% 10 minutes after deployment v2.4.9",
        "tags": ["cpu", "worker", "post-deployment"],
    },
    "memory_leak": {
        "id": "INC-002",
        "severity": "critical",
        "title": "OOM Killer invoked on app-server-1",
        "service": "app-server",
        "host": "app-server-1",
        "metric": "heap_used_mb",
        "threshold": 1900,
        "current_value": 2048,
        "fired_at": datetime.now().isoformat(),
        "summary": "app-server-1 heap usage reached 2048MB, OOM Killer terminated the process",
        "tags": ["memory", "oom", "java"],
    },
    "db_pool_exhaustion": {
        "id": "INC-003",
        "severity": "critical",
        "title": "DB connection pool exhausted on data-service",
        "service": "data-service",
        "host": "data-service-1",
        "metric": "db_pool_active",
        "threshold": 18,
        "current_value": 20,
        "fired_at": datetime.now().isoformat(),
        "summary": "data-service connection pool at 20/20, requests queuing up",
        "tags": ["database", "connection-pool", "performance"],
    },
    "downstream_timeout": {
        "id": "INC-004",
        "severity": "critical",
        "title": "payment-service timeout causing order failures",
        "service": "order-service",
        "host": "order-service-1",
        "metric": "upstream_latency_ms",
        "threshold": 3000,
        "current_value": 5100,
        "fired_at": datetime.now().isoformat(),
        "summary": "payment-service responding with 5s+ latency, order-service circuit breaker triggered",
        "tags": ["timeout", "downstream", "cascade"],
    },
    "disk_full": {
        "id": "INC-005",
        "severity": "critical",
        "title": "Disk usage at 98% on /data partition",
        "service": "file-service",
        "host": "file-service-1",
        "metric": "disk_usage_pct",
        "threshold": 90,
        "current_value": 98,
        "fired_at": datetime.now().isoformat(),
        "summary": "/data partition 98% full, log writes failing",
        "tags": ["disk", "storage", "infrastructure"],
    },
    "config_change": {
        "id": "INC-006",
        "severity": "critical",
        "title": "data-service failing after config reload",
        "service": "data-service",
        "host": "data-service-1",
        "metric": "error_count",
        "threshold": 10,
        "current_value": 55,
        "fired_at": datetime.now().isoformat(),
        "summary": "data-service error rate spiked immediately after config change webhook",
        "tags": ["config", "deployment", "regression"],
    },
    "slow_query": {
        "id": "INC-007",
        "severity": "warning",
        "title": "Slow queries detected on orders table",
        "service": "data-service",
        "host": "data-service-1",
        "metric": "db_query_duration_ms",
        "threshold": 1000,
        "current_value": 2500,
        "fired_at": datetime.now().isoformat(),
        "summary": "SELECT query on orders + items join taking 2.5s, missing index suspected",
        "tags": ["database", "slow-query", "performance"],
    },
    "network_partition": {
        "id": "INC-008",
        "severity": "critical",
        "title": "Network partition detected between zone-a and zone-b",
        "service": "cluster-manager",
        "host": "cluster-manager-1",
        "metric": "packet_loss_pct",
        "threshold": 10,
        "current_value": 62,
        "fired_at": datetime.now().isoformat(),
        "summary": "60%+ packet loss between zones, split-brain risk on partition orders-7",
        "tags": ["network", "partition", "split-brain"],
    },
    "cache_stampede": {
        "id": "INC-009",
        "severity": "warning",
        "title": "Cache hit ratio dropped to 12%, DB under load",
        "service": "cache-service",
        "host": "cache-service-1",
        "metric": "cache_hit_ratio_pct",
        "threshold": 50,
        "current_value": 12,
        "fired_at": datetime.now().isoformat(),
        "summary": "Product cache hit ratio collapsed from 95% to 12%, causing DB stampede",
        "tags": ["cache", "stampede", "database"],
    },
    "thread_deadlock": {
        "id": "INC-010",
        "severity": "critical",
        "title": "Thread deadlock detected in worker pool",
        "service": "worker",
        "host": "worker-1",
        "metric": "thread_pool_blocked",
        "threshold": 4,
        "current_value": 8,
        "fired_at": datetime.now().isoformat(),
        "summary": "8 threads BLOCKED in worker pool, request queue depth exceeding threshold",
        "tags": ["deadlock", "thread", "concurrency"],
    },
}

def generate_alert(scenario: str) -> dict:
    """Generate simulated alert for a given scenario."""
    return ALERT_TEMPLATES.get(scenario, ALERT_TEMPLATES["cpu_spike"])

# ---- Ground Truth definitions (exported for benchmark) ----

GROUND_TRUTH = {
    "cpu_spike": {
        "root_cause": "Deployment v2.4.9 introduced an infinite loop in worker-3's batch processing due to a bad boundary condition in pagination logic.",
        "mitigation": "L3 – Rollback deployment v2.4.9 to v2.4.8, then fix pagination loop in batch processor.",
    },
    "memory_leak": {
        "root_cause": "Session cache has no eviction policy, causing unbounded growth. Each new session allocates objects that are never garbage collected.",
        "mitigation": "L3 – Restart app-server-1. L2 – Add LRU eviction to session cache with max 10000 entries.",
    },
    "db_pool_exhaustion": {
        "root_cause": "A slow query on the orders+items join is holding connections for 2+ seconds each, saturating the 20-connection pool. Missing index on orders.status.",
        "mitigation": "L2 – Add index on orders.status. L2 – Increase pool size to 40 as temporary relief.",
    },
    "downstream_timeout": {
        "root_cause": "payment-service database lookup (db_lookup span) is taking 5s due to a full table scan on the transactions table after schema migration removed an index.",
        "mitigation": "L3 – Circuit-break payment-service calls. L2 – Restore missing index on transactions table.",
    },
    "disk_full": {
        "root_cause": "Log rotation is broken after a config change removed the max_history parameter. Logs accumulated for 3 weeks without cleanup.",
        "mitigation": "L2 – Manually clean old log files. L2 – Restore max_history=7 in log rotation config.",
    },
    "config_change": {
        "root_cause": "Config webhook set db.pool.size to the string 'zero' instead of integer 0. The config parser failed to validate type, causing connection pool initialization to crash.",
        "mitigation": "L3 – Rollback config change. L2 – Add type validation to config parser for numeric fields.",
    },
    "slow_query": {
        "root_cause": "Missing composite index on (orders.status, orders.created_at) causes full table scan. The orders table has grown to 5M rows, making scans expensive.",
        "mitigation": "L2 – Add composite index on orders(status, created_at). L2 – Update query to use indexed columns in WHERE clause.",
    },
    "network_partition": {
        "root_cause": "Network switch in zone-a has a faulty SFP module causing intermittent packet loss. Service discovery heartbeats from zone-b are not reaching zone-a nodes.",
        "mitigation": "L3 – Isolate zone-a traffic. L2 – Replace faulty SFP module on switch core-sw-03.",
    },
    "cache_stampede": {
        "root_cause": "Cache TTL was accidentally set to 1 second instead of 1 hour during a cache config update. All keys expire simultaneously, causing a thundering herd on the DB for hot product queries.",
        "mitigation": "L3 – Restart cache-service with correct TTL. L2 – Add staggered TTL jitter to prevent simultaneous expiry.",
    },
    "thread_deadlock": {
        "root_cause": "Deadlock between thread-1 (holds lock A, waiting for lock B) and thread-2 (holds lock B, waiting for lock A) in the order processing pipeline after a reordering of synchronized blocks in the latest commit.",
        "mitigation": "L3 – Restart worker pool. L2 – Reorder synchronized blocks to use consistent lock acquisition order (A before B).",
    },
}
