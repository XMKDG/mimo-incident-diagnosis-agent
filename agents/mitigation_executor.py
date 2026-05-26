from agents import BaseAgent, AgentContext

TOKEN_COST = 300_000

MITIGATION_PLANS = {
    "cpu_spike": {"level": "L3", "actions": ["rollback_deployment v2.4.9", "rate_limit worker-3"], "risk": "low"},
    "memory_leak": {"level": "L3", "actions": ["restart app-server-1", "set_max_heap 2048m"], "risk": "low"},
    "db_pool_exhaustion": {"level": "L2", "actions": ["add_index orders.status", "increase_pool_size 40"], "risk": "medium"},
    "downstream_timeout": {"level": "L3", "actions": ["circuit_break payment-service", "restore_index transactions"], "risk": "low"},
    "disk_full": {"level": "L2", "actions": ["clean_old_logs /data", "restore_log_rotation max_history=7"], "risk": "medium"},
    "config_change": {"level": "L3", "actions": ["rollback_config webhook", "add_type_validation config_parser"], "risk": "low"},
    "slow_query": {"level": "L2", "actions": ["add_composite_index orders(status,created_at)", "update_query_where_clause"], "risk": "low"},
    "network_partition": {"level": "L3", "actions": ["isolate_zone_a_traffic", "replace_sfp_module core-sw-03"], "risk": "medium"},
    "cache_stampede": {"level": "L3", "actions": ["restart_cache_service correct_ttl", "add_ttl_jitter"], "risk": "low"},
    "thread_deadlock": {"level": "L3", "actions": ["restart_worker_pool", "reorder_synchronized_blocks"], "risk": "low"},
}

class MitigationExecutorAgent(BaseAgent):
    def __init__(self):
        super().__init__("mitigation_executor", "Mitigation Executor Agent")

    def run(self, ctx: AgentContext) -> AgentContext:
        incident_id = ctx.incident_id
        plan = MITIGATION_PLANS.get(incident_id, {"level": "L2", "actions": ["manual_investigation"], "risk": "high"})

        safety_note = ""
        if plan["level"] == "L3":
            safety_note = "Auto-approved: all actions are reversible (rollback/restart/rate-limit)."
        else:
            safety_note = "Requires human approval before execution."

        ctx.mitigation_plan = {
            "level": plan["level"],
            "actions": plan["actions"],
            "risk": plan["risk"],
            "safety_note": safety_note,
            "auto_execute": plan["level"] == "L3",
        }

        ctx.add_finding(self.name, "info",
            title=f"Mitigation plan: Level {plan['level']} ({plan['risk']} risk)",
            detail=f"{len(plan['actions'])} actions planned. {safety_note}",
            evidence=plan['actions'])

        ctx.record_tokens(self.name, TOKEN_COST)
        return ctx
