"""Fault scenarios registry."""

from tools import generate_logs, generate_metrics, generate_traces, generate_alert, GROUND_TRUTH

SCENARIOS = [
    "cpu_spike",
    "memory_leak",
    "db_pool_exhaustion",
    "downstream_timeout",
    "disk_full",
    "config_change",
    "slow_query",
    "network_partition",
    "cache_stampede",
    "thread_deadlock",
]

def load_scenario(name: str) -> dict:
    """Load a complete fault scenario with alert, logs, metrics, traces, and ground truth."""
    if name not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {name}. Available: {SCENARIOS}")

    alert = generate_alert(name)
    return {
        "name": name,
        "alert": alert,
        "logs": {"entries": generate_logs(name, count=25)},
        "metrics": generate_metrics(name, points=60),
        "traces": {"traces": generate_traces(name)},
        "ground_truth": GROUND_TRUTH.get(name, {}),
    }
