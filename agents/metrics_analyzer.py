from agents import BaseAgent, AgentContext

TOKEN_COST = 250_000

class MetricsAnalyzerAgent(BaseAgent):
    def __init__(self):
        super().__init__("metrics_analyzer", "Metrics Analyzer Agent")

    def run(self, ctx: AgentContext) -> AgentContext:
        metrics = ctx.metrics
        for name, series in metrics.items():
            if not series:
                continue
            values = [p["value"] for p in series]
            avg = sum(values) / len(values)
            peak = max(values)
            # detect spike: if last 20% of values are significantly higher
            split = len(values) * 4 // 5
            early_avg = sum(values[:split]) / max(split, 1)
            late_avg = sum(values[split:]) / max(len(values) - split, 1)

            if late_avg > early_avg * 2:
                ctx.add_finding(self.name, "critical",
                    title=f"Anomaly in {name}",
                    detail=f"Late-period avg {late_avg:.1f} vs early avg {early_avg:.1f} ({((late_avg/early_avg)-1)*100:.0f}% increase). Peak: {peak:.1f}",
                    evidence=[f"Metric: {name}, Avg: {avg:.1f}, Peak: {peak:.1f}"])
            elif late_avg > early_avg * 1.3:
                ctx.add_finding(self.name, "warning",
                    title=f"Trend anomaly in {name}",
                    detail=f"Moderate increase: late avg {late_avg:.1f} vs early {early_avg:.1f}.",
                    evidence=[f"Metric: {name}"])

        ctx.record_tokens(self.name, TOKEN_COST)
        return ctx
