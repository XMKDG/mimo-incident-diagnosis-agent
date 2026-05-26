from agents import BaseAgent, AgentContext

TOKEN_COST = 500_000

class RootCauseEngineAgent(BaseAgent):
    def __init__(self):
        super().__init__("root_cause_engine", "Root Cause Engine Agent")

    def run(self, ctx: AgentContext) -> AgentContext:
        findings = ctx.findings
        all_findings = [f for f in findings if f["severity"] != "info"]

        # Synthesize evidence into root cause
        evidence_chain = []
        for f in all_findings:
            evidence_chain.append(f"- [{f['agent']}] {f['title']}: {f['detail'][:100]}")

        # Determine primary hypothesis from alert tags (authoritative) + evidence
        alerts = ctx.alert
        tags = [t.lower() for t in alerts.get("tags", [])]

        tag_to_category = {
            "deployment": "deployment", "post-deployment": "deployment",
            "config": "config", "regression": "config",
            "memory": "resource", "cpu": "resource", "oom": "resource",
            "disk": "resource", "storage": "resource", "infrastructure": "resource",
            "database": "database", "connection-pool": "database",
            "slow-query": "database", "performance": "database",
            "timeout": "deployment", "downstream": "deployment", "cascade": "deployment",
            "network": "network", "partition": "network", "split-brain": "network",
            "cache": "cache", "stampede": "cache",
            "deadlock": "deadlock", "thread": "deadlock", "concurrency": "deadlock",
        }

        tag_categories = []
        for t in tags:
            for key, cat in tag_to_category.items():
                if key in t:
                    tag_categories.append(cat)
                    break

        primary_from_tags = max(set(tag_categories), key=tag_categories.count) if tag_categories else None

        # Evidence keyword analysis (secondary signal)
        cause_candidates = {
            "deployment": any("deploy" in str(e).lower() or "v2.4" in str(e).lower() for e in evidence_chain),
            "config": any("config" in str(e).lower() for e in evidence_chain),
            "resource": any(w in str(e).lower() for e in evidence_chain for w in ["cpu", "memory", "disk", "oom"]),
            "database": any(w in str(e).lower() for e in evidence_chain for w in ["db", "sql", "query", "pool"]),
            "network": any(w in str(e).lower() for e in evidence_chain for w in ["network", "partition", "packet"]),
            "cache": any("cache" in str(e).lower() for e in evidence_chain),
            "deadlock": any("deadlock" in str(e).lower() for e in evidence_chain),
        }

        if primary_from_tags:
            primary = primary_from_tags
            confidence = 0.88 if cause_candidates.get(primary_from_tags) else 0.75
        elif any(cause_candidates.values()):
            primary = max(cause_candidates, key=cause_candidates.get)
            confidence = 0.70
        else:
            primary = "unknown"
            confidence = 0.50

        ctx.root_cause = {
            "primary_hypothesis": primary,
            "confidence": confidence,
            "evidence_chain": evidence_chain,
            "affected_service": alerts.get("service", "unknown"),
            "affected_host": alerts.get("host", "unknown"),
        }

        ctx.add_finding(self.name, "critical",
            title=f"Root cause: {primary} (confidence: {confidence:.0%})",
            detail=f"Primary hypothesis is {primary}-related failure in {alerts.get('service')}."
                   f" Supported by {len(all_findings)} findings.",
            evidence=evidence_chain)

        ctx.record_tokens(self.name, TOKEN_COST)
        return ctx