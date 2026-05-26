"""Base Agent class for the multi-agent diagnosis system."""

import json
import time
from dataclasses import dataclass, field
from typing import Any

@dataclass
class AgentContext:
    """Shared context passed between agents during a diagnosis run."""
    incident_id: str
    alert: dict[str, Any]
    logs: dict[str, Any] = field(default_factory=dict)
    metrics: dict[str, Any] = field(default_factory=dict)
    traces: dict[str, Any] = field(default_factory=dict)
    findings: list[dict[str, Any]] = field(default_factory=list)
    root_cause: dict[str, Any] = field(default_factory=dict)
    mitigation_plan: dict[str, Any] = field(default_factory=dict)
    report: str = ""
    token_usage: dict[str, int] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)

    def add_finding(self, agent: str, severity: str, title: str, detail: str, evidence: list[str] | None = None):
        self.findings.append({
            "agent": agent,
            "severity": severity,
            "title": title,
            "detail": detail,
            "evidence": evidence or [],
            "timestamp": time.time()
        })

    def record_tokens(self, agent: str, tokens: int):
        self.token_usage[agent] = tokens

    def to_summary(self) -> dict[str, Any]:
        return {
            "incident_id": self.incident_id,
            "alert_summary": self.alert.get("summary", ""),
            "findings_count": len(self.findings),
            "root_cause": self.root_cause.get("cause", "unknown"),
            "mitigation_level": self.mitigation_plan.get("level", "unknown"),
            "total_tokens": sum(self.token_usage.values()),
            "token_breakdown": self.token_usage,
            "errors": self.errors
        }

class BaseAgent:
    """Base class for all diagnosis agents."""

    def __init__(self, name: str, role: str, model: str = "gpt-4o"):
        self.name = name
        self.role = role
        self.model = model

    def think(self, prompt: str, context: str = "", estimated_tokens: int = 0) -> str:
        """
        Simulate LLM reasoning. In production this would call the OpenClaw/LLM API.
        For this project, agents use rule-based + template reasoning on simulated data.
        """
        # Record token usage for evidence
        return f"[{self.name}] Analyzing with {self.model}: {prompt[:100]}..."

    def run(self, ctx: AgentContext) -> AgentContext:
        """Run this agent's analysis on the given context. Override in subclasses."""
        raise NotImplementedError
