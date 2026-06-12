---
metadata:
  type: governance
  slug: hitl-sap-writes
  name: "HITL: SAP Write Operations"
  version: "1.0.0"
  description: >
    Human-in-the-Loop governance policy for all SAP write operations.
    Any agent node that performs a CREATE, UPDATE, or DELETE via SAP RFC
    must be interrupted before execution and approved by an authorized user.
    Unapproved requests are rejected; approval timeout escalates to admin.
  author: getraind
  tags: [hitl, governance, sap, approval, interrupt, audit, compliance]

spec:
  # ── Interrupt configuration ────────────────────────────────────────────────
  interrupts:
    - id: sap-write-approval
      description: "Approve SAP write operation before execution"

      # When to trigger the interrupt
      trigger: before_node              # before_node | on_condition | on_tool_call
      # List of node IDs that require approval before running.
      # These must match topology.interrupt_before in the agent MD.
      applies_to_nodes:
        - sap_write_executor
        - sap_bapi_create
        - sap_bapi_update
        - sap_post_document

      # Condition-based interrupt (alternative to before_node)
      # trigger: on_condition
      # condition: "state.get('sap_operation') in ('CREATE', 'UPDATE', 'DELETE')"

      # ── Approvers ────────────────────────────────────────────────────────
      approvers:
        - role: sap_admin               # Users with this role in Keycloak can approve
        - role: sap_write_approver
        # - username: specific_user     # grant specific users approval rights

      # ── Timeout ──────────────────────────────────────────────────────────
      timeout_seconds: 3600             # 1 hour; agent pauses here via MongoDBSaver checkpoint
      on_timeout: escalate              # reject | escalate | auto_approve (never use auto_approve for writes)
      escalation:
        to_role: sap_admin
        notify_via: [email, ui_alert]
        secondary_timeout_seconds: 7200 # 2 more hours before final rejection

      # ── Post-approval ─────────────────────────────────────────────────────
      on_approve:
        resume_with_route: "approved"   # sets state["route"] = "approved" on resume
        log_approver: true              # record approver identity in audit log
      on_reject:
        resume_with_route: "rejected"
        notify_requester: true

  # ── Audit requirements ────────────────────────────────────────────────────
  audit:
    log_all_inputs:        true         # log state before interrupt
    log_all_outputs:       true         # log state after approval/rejection
    log_approver_identity: true         # who approved, when, from which IP
    retention_days:        2555         # 7 years (SAP compliance requirement)
    immutable:             true         # audit records must not be editable

  # ── Applies to ────────────────────────────────────────────────────────────
  applies_to_agents:
    - sap-assistant
    - sap-procurement-agent
    - "*:sap_write_executor"            # any agent that has a node named sap_write_executor

usage:
  wiring: |
    # In AgentFactory._compile(), governance primitives are read from the registry
    # and used to set interrupt_before on graph.compile():
    #
    # graph.compile(
    #     checkpointer=checkpointer,
    #     interrupt_before=["sap_write_executor", "sap_bapi_create"],
    # )
    #
    # The LangGraph MongoDBSaver checkpointer saves state at the interrupt point.
    # The WebSocket sends an "interrupt" event to the UI; the user approves/rejects
    # via the Studio UI; the UI resumes the graph with:
    #
    # graph.update_state(config, {"route": "approved"}, as_node="human_approval")
    # async for event in graph.astream(None, config):
    #     ...

  resume_state_update:
    approved: {route: "approved"}
    rejected: {route: "rejected"}
---

## Description

This governance policy enforces a Human-in-the-Loop checkpoint before any SAP
write operation. It leverages LangGraph's `interrupt_before` mechanism together
with `MongoDBSaver` checkpointing to pause the agent graph and await human
decision.

## Interrupt Flow

```
Agent runs
  ↓
Reaches sap_write_executor node
  ↓
LangGraph hits interrupt_before → MongoDBSaver writes checkpoint
  ↓
WebSocket: {type: "interrupt", node: "sap_write_executor", payload: state_summary}
  ↓
AI Studio UI: shows pending approval card to authorized users
  ↓
Approver clicks Approve / Reject
  ↓
ws.py: graph.update_state(config, {"route": "approved"})
       graph.astream(None, config) resumes from checkpoint
  ↓
Agent continues (or terminates on rejection)
```

## Agent Topology Requirements

Agents subject to this policy **must** include these topology entries:

```yaml
topology:
  interrupt_before: [sap_write_executor]   # triggers HITL pause
  nodes:
    - id: sap_write_executor
      type: tool_call
      config: {tool: sap_rfc, cache: false}
    - id: handle_rejection
      type: llm_agent
      role: executor
  conditional_edges:
    - from: human_approval_gate          # virtual node set by governance
      options:
        - condition: approved
          to: sap_write_executor
        - condition: rejected
          to: handle_rejection
```

## Audit Trail

Every interrupt event generates an audit record in MongoDB `Traces`:

```json
{
  "event_type":      "governance_interrupt",
  "session_id":      "...",
  "username":        "requester",
  "agent_slug":      "sap-assistant",
  "node":            "sap_write_executor",
  "governance_slug": "hitl-sap-writes",
  "interrupt_id":    "sap-write-approval",
  "decision":        "approved",
  "approver":        "admin_user",
  "decision_time":   "2026-06-08T14:23:00Z",
  "wait_time_s":     142,
  "timestamp":       "2026-06-08T14:21:00Z"
}
```

Audit records are retained for 7 years (`retention_days: 2555`) and marked
immutable — no updates or deletes are permitted on these documents.

## HITL UI Contract

The WebSocket sends this payload to the Studio UI when an interrupt fires:

```json
{
  "type":    "interrupt",
  "node":    "sap_write_executor",
  "summary": {
    "operation":       "BAPI_GOODSMVT_CREATE",
    "material":        "100-001",
    "plant":           "1000",
    "quantity":        "50 EA",
    "movement_type":   "101"
  },
  "governance": {
    "policy":          "hitl-sap-writes",
    "approvers":       ["sap_admin", "sap_write_approver"],
    "timeout_seconds": 3600
  }
}
```

The Studio UI renders an approval card with Approve / Reject buttons, visible
only to users with the `sap_admin` or `sap_write_approver` Keycloak role.
