from agents import BaseAgent, AgentContext

TOKEN_COST = 500_000

class DiagnosisCoordinatorAgent(BaseAgent):
    def __init__(self):
        super().__init__("diagnosis_coordinator", "Diagnosis Coordinator Agent")

    def run(self, ctx: AgentContext) -> AgentContext:
        findings = ctx.findings
        high_severity = [f for f in findings if f["severity"] in ("critical", "error")]

        ctx.add_finding(
            agent=self.name, severity="info",
            title=f"Diagnosis coordination complete: {len(findings)} findings ({len(high_severity)} high-severity)",
            detail=f"Coordinated analysis across log, metrics, and trace agents. "
                   f"Incident {ctx.incident_id} affects service {ctx.alert.get('service')}.",
            evidence=[f["title"] for f in findings],
        )
        ctx.record_tokens(self.name, TOKEN_COST)
        return ctx
