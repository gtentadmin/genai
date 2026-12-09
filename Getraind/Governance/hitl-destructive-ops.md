---
metadata:
  type: governance
  slug: hitl-destructive-ops
  name: "HITL: State-Changing Operations"
  version: "2.0.0"
  description: >
    Human approval before an agent changes anything on the platform. Enforced in code
    for every agent that has platform tools: reads run freely, any change pauses until
    a person approves it.
  author: getraind
  tags: [hitl, governance, approval, delete, interrupt, safety]

spec:
  trigger: on_tool_call
  gate:
    always_requires_approval:
      - "any request that is not a plain read (create, update, delete, action)"
      - "any operation whose name implies delete, remove, destroy, reset, revoke, stop, restart, lock, password, assign, drop, kill, truncate or wipe"
    never_gated: ["read-only lookups", "web search"]
    per_agent_overrides: "spec.governance_config.sensitive_tools / safe_tools in the agent definition"
  approver: "the signed-in user, in the chat, before the action runs"
  on_reject: "the action is not run and the agent says so"
  pre_interrupt:
    summarise: true
    summary_prompt: >
      In two or three plain sentences say exactly what will change, for which item, and any
      known side effect. No technical names.
  not_implemented:
    - approver queues by role (WebDmnAdmin / WebEntAdmin)
    - approval timeout and escalation
    - immutable approval audit trail (approvals are recorded in the run trace only)

  applies_to_agents: "*"

usage:
  wiring: |
    factory/react_graph.py routes pending tool calls through the hitl node when
    is_sensitive_call() (factory/tools.py) says so; the node uses LangGraph interrupt()
    and the WebSocket resumes the run when the user approves or rejects.
---

## HITL: State-Changing Operations

No agent can change platform data without a person approving it.

Open items: the chat UI does not yet show the approval prompt, so a gated action waits
until it is implemented; role-based approvers, timeouts and an audit trail are planned.
