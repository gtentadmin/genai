---
metadata:
  type: governance
  slug: token-budget
  name: "Token Budget Cap"
  version: "1.0.0"
  description: >
    Enforces per-run and per-user token budgets to prevent runaway agent
    loops and uncontrolled LLM cost. Triggers a warning at 80% of budget,
    forces a graceful stop at 100%, and logs overruns to Traces.
  author: getraind
  tags: [governance, tokens, budget, cost, safety, loop-guard]

spec:
  budget:
    # ── Per agent run ──────────────────────────────────────────────────────
    per_run:
      max_total_tokens: 50000       # prompt + completion combined
      max_iterations:   25          # LangGraph node traversal count
      max_tool_calls:   40          # total tool calls across the run
      warn_at_pct:      80          # emit warning event at 80% of any limit

    # ── Per user per day (rolling 24h window, tracked in Traces) ───────────
    per_user_daily:
      max_total_tokens: 500000      # ~500K tokens/user/day
      max_runs:         100         # max agent runs per user per day
      # Resets at midnight UTC.

    # ── Per session ────────────────────────────────────────────────────────
    per_session:
      max_total_tokens: 100000      # cumulative across all turns in a session

  # ── Actions on limit hit ──────────────────────────────────────────────────
  on_per_run_budget_exceeded:
    action: graceful_stop           # graceful_stop | hard_stop | warn_only
    message: >
      I've reached my processing limit for this request. I'll summarise what
      I've done so far and you can continue in a new message if needed.
    include_partial_result: true    # return whatever was completed so far

  on_per_user_daily_exceeded:
    action: block
    message: >
      You've reached your daily AI usage limit. Your quota resets at midnight
      UTC. Contact your admin if you need a temporary increase.

  on_per_session_exceeded:
    action: warn_and_continue       # allow but emit warning
    warning: >
      This conversation has used a large number of tokens. Consider starting
      a new conversation for better performance.

  # ── Monitoring ────────────────────────────────────────────────────────────
  monitoring:
    emit_warning_event: true        # fire hook event at warn_at_pct threshold
    log_to_traces: true             # write budget watermark to Traces collection
    alert_admin_on_breach: false    # set true to notify WebDmnAdmin on limit hit

  applies_to_agents: "*"

usage:
  priority: 1                       # runs first (lowest number = highest priority)
  wiring: |
    Checked by AgentFactory inside the LangGraph step callback.
    On per_run budget exceeded, the graph is instructed to route to END
    via a synthetic "budget_exceeded" edge, and the on_budget_exceeded
    message is appended to the state as the final assistant message.
---

## Token Budget Cap

Prevents infinite loops, accidental cost overruns, and agent "runaway" scenarios
where a model keeps generating or calling tools without making progress.

### Budget Hierarchy

```
per_run  ───────────── guards a single request  (50K tokens / 25 iterations)
per_session ─────────── guards one conversation  (100K tokens cumulative)
per_user_daily ──────── guards platform-wide cost (500K tokens / 24h)
```

### Graceful vs Hard Stop

| Mode | Behaviour |
|---|---|
| `graceful_stop` | Agent summarises progress, returns partial result, exits cleanly |
| `hard_stop` | Agent exits immediately; no partial result |
| `warn_only` | Continue running, but emit a warning event |
| `block` | Reject the request before it starts |

`graceful_stop` is preferred for per-run limits — users get useful output
even from truncated runs. `block` is appropriate for daily exhaustion.

### Tuning

Adjust `max_total_tokens` per agent in the agent's `spec.budget_override`
field (when implemented) to allow research or analysis agents higher limits
while keeping conversational agents lean.
