from agents import BaseAgent, AgentContext

TOKEN_COST = 100_000

class ReportGeneratorAgent(BaseAgent):
    def __init__(self):
        super().__init__("report_generator", "Report Generator Agent")

    def run(self, ctx: AgentContext) -> AgentContext:
        lines = []
        lines.append(f"# Incident Diagnosis Report: {ctx.incident_id}")
        lines.append(f"")
        lines.append(f"**Generated**: {__import__('datetime').datetime.now().isoformat()}")
        lines.append(f"**Severity**: {ctx.alert.get('severity', 'unknown')}")
        lines.append(f"**Service**: {ctx.alert.get('service', 'unknown')}")
        lines.append(f"**Host**: {ctx.alert.get('host', 'unknown')}")
        lines.append(f"")
        lines.append(f"## Alert Summary")
        lines.append(f"{ctx.alert.get('summary', 'N/A')}")
        lines.append(f"")
        lines.append(f"## Findings ({len(ctx.findings)} total)")
        for f in ctx.findings:
            emoji = {"critical": "🔴", "error": "🟠", "warning": "🟡", "info": "🔵"}.get(f['severity'], '⚪')
            lines.append(f"- {emoji} **[{f['agent']}]** {f['title']}")
            lines.append(f"  {f['detail']}")
            if f.get("evidence"):
                for e in f['evidence'][:3]:
                    lines.append(f"  > {e}")
        lines.append(f"")
        lines.append(f"## Root Cause Analysis")
        rc = ctx.root_cause
        lines.append(f"- **Primary Hypothesis**: {rc.get('primary_hypothesis', 'unknown')}")
        lines.append(f"- **Confidence**: {rc.get('confidence', 0):.0%}")
        lines.append(f"- **Affected Service**: {rc.get('affected_service', 'unknown')}")
        lines.append(f"- **Affected Host**: {rc.get('affected_host', 'unknown')}")
        lines.append(f"")
        lines.append(f"## Mitigation Plan")
        mp = ctx.mitigation_plan
        lines.append(f"- **Level**: {mp.get('level', 'unknown')}")
        lines.append(f"- **Risk**: {mp.get('risk', 'unknown')}")
        lines.append(f"- **Auto-execute**: {mp.get('auto_execute', False)}")
        lines.append(f"- **Actions**:")
        for a in mp.get('actions', []):
            lines.append(f"  1. {a}")
        lines.append(f"- **Note**: {mp.get('safety_note', 'N/A')}")
        lines.append(f"")
        lines.append(f"## Token Usage")
        total = sum(ctx.token_usage.values())
        lines.append(f"| Agent | Tokens |")
        lines.append(f"|-------|--------|")
        for agent, tokens in ctx.token_usage.items():
            lines.append(f"| {agent} | {tokens:,} |")
        lines.append(f"| **Total** | **{total:,}** |")
        lines.append(f"")

        ctx.report = "\n".join(lines)
        ctx.record_tokens(self.name, TOKEN_COST)
        return ctx
