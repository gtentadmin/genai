---
metadata:
  type: governance
  slug: token-budget
  name: "Usage Limits & Loop Guards"
  version: "2.0.0"
  description: >
    The limits that actually bound agent cost and runaway loops today, and the
    token-budget limits that are planned but not yet enforced.
  author: getraind
  tags: [governance, budget, cost, safety, loop-guard]

spec:
  enforced:
    per_message_turns:
      limit: "Max turns (default 15, hard cap 30)"
      where: "AI Studio > Settings > Model Gateway > Agent & runtime"
      on_exceeded: stop with an explanatory message
    per_provider_spend:
      limit: "monthly cap per provider (Anthropic 5, OpenAI 3, Gemini 2 USD)"
      where: "conf/litellm/config.yaml router_settings.provider_budget_config"
      on_exceeded: the gateway skips that provider and tries the next one
    request_rate:
      per_session: "10/min, 60/hour"
      per_user: "20/min, 200/hour, 1000/day"
      exempt: platform administrators
    repeated_lookups: "after 3 endpoint lookups in one message the agent is told to stop and act"
  not_enforced:
    - per-run, per-session and per-user token budgets (50k / 100k / 500k)
    - warning events at 80 percent of a budget
    - per-user spend caps

  applies_to_agents: "*"
---

## Usage Limits & Loop Guards

| Limit | Enforced |
|---|---|
| Turns per message | Yes (setting) |
| Spend per provider per month | Yes (gateway) |
| Requests per user and session | Yes |
| Tokens per run / session / day | No |

Token budgets need a usage counter per user; add it before opening the platform to many tenants.
