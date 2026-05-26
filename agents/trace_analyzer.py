from agents import BaseAgent, AgentContext

TOKEN_COST = 250_000

class TraceAnalyzerAgent(BaseAgent):
    def __init__(self):
        super().__init__("trace_analyzer", "Trace Analyzer Agent")

    def run(self, ctx: AgentContext) -> AgentContext:
        traces = ctx.traces.get("traces", [])
        for trace in traces:
            spans = trace.get("spans", [])
            slow_spans = [s for s in spans if s.get("duration_ms", 0) > 1000]
            error_spans = [s for s in spans if s.get("status") in ("error", "timeout")]

            if error_spans:
                bottleneck = trace.get("bottleneck", "unknown")
                ctx.add_finding(self.name, "critical",
                    title=f"Bottleneck identified: {bottleneck}",
                    detail=f"{len(error_spans)} failing spans. Trace {trace.get('trace_id')} shows cascading failure.",
                    evidence=[f"{s['service']}/{s['operation']}: {s['duration_ms']}ms ({s['status']})"
                              for s in error_spans])
            elif slow_spans:
                ctx.add_finding(self.name, "warning",
                    title=f"{len(slow_spans)} slow spans detected",
                    detail="Elevated latency observed in distributed trace.",
                    evidence=[f"{s['service']}: {s['duration_ms']}ms" for s in slow_spans])

        ctx.record_tokens(self.name, TOKEN_COST)
        return ctx
