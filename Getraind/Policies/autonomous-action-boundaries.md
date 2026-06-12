---
metadata:
  type: policy
  slug: autonomous-action-boundaries
  name: "Autonomous Action Boundaries"
  version: "1.0.0"
  description: >
    Defines what AI agents are permitted to do autonomously versus what requires
    explicit user confirmation or HITL approval. Organises all platform operations
    into three tiers: autonomous (no confirmation), confirm-first (ask before doing),
    and governed (HITL required). This is the master policy that governs agent
    autonomy across the entire Getraind platform.
  author: getraind
  tags: [autonomy, safety, agentic, hitl, boundaries, policy, governance]

spec:
  # ── Tier 1: Autonomous — no confirmation needed ────────────────────────────
  autonomous:
    description: >
      Read-only operations and low-risk informational queries. The agent
      executes these immediately without asking the user for confirmation.
    operations:
      users:
        - user.list
        - user.get
      tenants:
        - tenant.list
        - tenant.get
        - tenant.services.get
      groups:
        - group.list
        - group.get
      roles:
        - role.list
        - role.get
        - role.catalogue
      vm:
        - vm.list
        - vm.get
      datacenter:
        - datacenter.list
        - datacenter.get
      sap:
        - sap.list
        - sap.get
        - sap.users.list
      tools:
        - sap-rfc (read-only RFCs: RFC_READ_TABLE, RFC_PING, FUNCTION_EXISTS,
            BAPI_*_GETLIST, BAPI_*_GETDETAIL)

  # ── Tier 2: Confirm-first — agent must state intent and get "yes" ──────────
  confirm_first:
    description: >
      Write operations that are reversible or low-risk. The agent must present
      a plain-English summary of what it is about to do and wait for the user
      to confirm ("yes", "go ahead", "do it") before executing.
      A single message confirmation is sufficient — no separate approval workflow.
    operations:
      users:
        - user.invite
        - user.update
        - user.verify
        - user.resend-invite
      tenants:
        - tenant.create
        - tenant.update
        - tenant.services.update
      groups:
        - group.create
        - group.user.add
        - group.user.remove
        - group.role.assign
        - group.role.remove
      roles:
        - role.create
        - role.update
      vm:
        - vm.create
        - vm.update
        - vm.power.start
        - vm.power.stop
        - vm.power.reboot
      datacenter:
        - datacenter.create
        - datacenter.update
        - datacenter.host.add
        - datacenter.host.remove
      sap:
        - sap.create
        - sap.start
        - sap.stop
        - sap.restart
      tools:
        - sap-rfc (write RFCs: BAPI_*_CREATEFROMDATA, BAPI_*_CHANGE, posting BAPIs)

  # ── Tier 3: Governed — HITL approval required ─────────────────────────────
  governed:
    description: >
      Irreversible or high-impact operations. These trigger the HITL governance
      flow defined in the hitl-destructive-ops and hitl-sap-writes governance
      primitives. The agent cannot proceed until an authorised approver acts.
    operations:
      users:
        - user.delete
      tenants:
        - tenant.delete
      groups:
        - group.delete
        - group.user.remove-from-tenant
      roles:
        - role.delete
      vm:
        - vm.delete
      datacenter:
        - datacenter.delete
      sap:
        - sap.delete
        - sap-rfc (dangerous BAPIs: BAPI_GOODSMVT_CREATE in production,
            BAPI_ACC_DOCUMENT_POST, BAPI_PAYROLL_*)
    governance_primitives:
      - hitl-destructive-ops
      - hitl-sap-writes

  # ── Override rules ────────────────────────────────────────────────────────
  overrides:
    - condition: "caller_role in ('WebDmnAdmin',)"
      # Platform super-admins can skip confirm-first for most operations.
      # They cannot skip governed (HITL) operations.
      tier_override: autonomous
      applies_to_tiers: [confirm_first]

    - condition: "agent_slug == 'automated-pipeline'"
      # Automation pipeline agents skip confirm-first (they're script-driven, not interactive).
      tier_override: autonomous
      applies_to_tiers: [confirm_first]

  applies_to_agents: "*"

usage:
  wiring: |
    AgentFactory reads this policy to:
    1. Inject confirm-first instructions into the system prompt (via tool-call-discipline guideline)
    2. Register governed operations with the HITL governance primitives
    3. Set LangGraph interrupt_before for governed operation nodes
---

## Autonomous Action Boundaries Policy

The master policy controlling agent autonomy. Every platform operation belongs
to exactly one of three tiers.

### Decision Tree

```
Agent wants to call a tool
        │
        ▼
 Is this operation in Tier 1 (Autonomous)?
        │ Yes → execute immediately
        │ No ↓
 Is this in Tier 2 (Confirm-first)?
        │ Yes → present summary → wait for user "yes" → execute
        │ No ↓
 Tier 3 (Governed)
        └── trigger HITL flow → wait for approver → execute or reject
```

### Design Principles

**Fail safe:** When an operation's tier is unknown, default to Tier 3 (governed).

**Reversibility drives tier:** If an operation can be undone in < 5 minutes by
a non-admin user, it can be Tier 2. If it requires admin intervention or is
permanent, it belongs in Tier 3.

**Speed for reads:** All read operations are Tier 1. Agents should never ask
"are you sure you want me to list your tenants?" — that is unhelpful friction.

### Relationship to Governance Primitives

This policy defines **what** triggers HITL. The governance primitives
(`hitl-destructive-ops`, `hitl-sap-writes`) define **how** the HITL flow
works (approvers, timeouts, escalation). Both must be active for governed
operations to work correctly.
