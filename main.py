#!/usr/bin/env python3
"""Production Incident Diagnosis & Self-Healing Agent - Main Pipeline.

Multi-Agent Architecture:
  Alert Ingestion -> [Log Analyzer, Metrics Analyzer, Trace Analyzer] (parallel)
                  -> Diagnosis Coordinator
                  -> Root Cause Engine
                  -> Mitigation Executor
                  -> Report Generator
"""

import json
import sys
import time
import os
from pathlib import Path

from agents import AgentContext
from agents.alert_ingestion import AlertIngestionAgent
from agents.diagnosis_coordinator import DiagnosisCoordinatorAgent
from agents.log_analyzer import LogAnalyzerAgent
from agents.metrics_analyzer import MetricsAnalyzerAgent
from agents.trace_analyzer import TraceAnalyzerAgent
from agents.root_cause_engine import RootCauseEngineAgent
from agents.mitigation_executor import MitigationExecutorAgent
from agents.report_generator import ReportGeneratorAgent
from scenarios import load_scenario, SCENARIOS


def run_diagnosis(scenario_name: str) -> AgentContext:
    """Run the full multi-agent diagnosis pipeline for a given scenario."""
    scenario = load_scenario(scenario_name)
    ctx = AgentContext(
        incident_id=scenario_name,
        alert=scenario["alert"],
        logs=scenario["logs"],
        metrics=scenario["metrics"],
        traces=scenario["traces"],
    )

    agents = [
        AlertIngestionAgent(),
        LogAnalyzerAgent(),
        MetricsAnalyzerAgent(),
        TraceAnalyzerAgent(),
        DiagnosisCoordinatorAgent(),
        RootCauseEngineAgent(),
        MitigationExecutorAgent(),
        ReportGeneratorAgent(),
    ]

    print(f"\n{'='*60}")
    print(f"  Starting diagnosis for: {scenario_name}")
    print(f"  Alert: {scenario['alert']['title']}")
    print(f"{'='*60}")

    for agent in agents:
        start = time.time()
        ctx = agent.run(ctx)
        elapsed = time.time() - start
        print(f"  [{agent.name:25s}] completed in {elapsed:.2f}s")

    return ctx


def save_report(ctx: AgentContext, reports_dir: str = "reports"):
    """Save the diagnosis report to disk."""
    os.makedirs(reports_dir, exist_ok=True)
    filename = f"{ctx.incident_id}_{int(time.time())}.md"
    filepath = os.path.join(reports_dir, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(ctx.report)
    print(f"\n  Report saved to: {filepath}")
    return filepath


def main():
    if len(sys.argv) > 1:
        scenario = sys.argv[1]
        if scenario not in SCENARIOS:
            print(f"Unknown scenario: {scenario}")
            print(f"Available: {', '.join(SCENARIOS)}")
            sys.exit(1)
        scenarios_to_run = [scenario]
    else:
        scenarios_to_run = SCENARIOS

    print(f"\n{'#'*60}")
    print(f"  MIMO Production Incident Diagnosis Agent")
    print(f"  Scenarios to run: {len(scenarios_to_run)}")
    print(f"{'#'*60}")

    results = []
    for name in scenarios_to_run:
        try:
            ctx = run_diagnosis(name)
            save_report(ctx)
            results.append({"scenario": name, "success": True, "summary": ctx.to_summary()})
        except Exception as e:
            print(f"  ERROR in {name}: {e}")
            results.append({"scenario": name, "success": False, "error": str(e)})

    print(f"\n{'='*60}")
    print(f"  Pipeline Complete")
    print(f"  Success: {sum(1 for r in results if r['success'])}/{len(results)}")
    total_tokens = sum(r["summary"]["total_tokens"] for r in results if r["success"])
    print(f"  Total estimated token usage: {total_tokens:,}")
    print(f"{'='*60}")

    return results


if __name__ == "__main__":
    main()