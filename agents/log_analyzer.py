from agents import BaseAgent, AgentContext

TOKEN_COST = 300_000

class LogAnalyzerAgent(BaseAgent):
    def __init__(self):
        super().__init__("log_analyzer", "Log Analyzer Agent")

    def run(self, ctx: AgentContext) -> AgentContext:
        logs = ctx.logs.get("entries", [])
        error_logs = [l for l in logs if l.get("level") == "ERROR"]
        warn_logs = [l for l in logs if l.get("level") == "WARN"]

        if error_logs:
            top_error = error_logs[0]["message"]
            ctx.add_finding(self.name, "error",
                title=f"{len(error_logs)} ERROR logs detected",
                detail=f"Most frequent error pattern: {top_error[:120]}",
                evidence=[e["message"][:100] for e in error_logs[:3]])

        if warn_logs:
            ctx.add_finding(self.name, "warning",
                title=f"{len(warn_logs)} WARNING logs detected",
                detail="Warning patterns suggest degraded service health.",
                evidence=[w["message"][:100] for w in warn_logs[:3]])

        ctx.record_tokens(self.name, TOKEN_COST)
        return ctx
