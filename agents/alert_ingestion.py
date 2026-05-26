from agents import BaseAgent, AgentContext

TOKEN_COST = 300_000

class AlertIngestionAgent(BaseAgent):
    def __init__(self):
        super().__init__("alert_ingestion", "Alert Ingestion Agent")

    def run(self, ctx: AgentContext) -> AgentContext:
        alert = ctx.alert
        severity_map = {"critical": "P0", "warning": "P1", "info": "P2"}
        priority = severity_map.get(alert.get("severity", "info"), "P2")

        ctx.add_finding(
            agent=self.name, severity="info",
            title=f"Alert received: {alert.get('title', 'Unknown')}",
            detail=f"Priority {priority}, service={alert.get('service')}, host={alert.get('host')}",
            evidence=[f"Metric {alert.get('metric')} = {alert.get('current_value')} (threshold: {alert.get('threshold')})"],
        )
        ctx.record_tokens(self.name, TOKEN_COST)
        return ctx
