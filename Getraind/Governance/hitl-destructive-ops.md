---
metadata:
  type: governance
  slug: hitl-destructive-ops
  name: "HITL: Destructive Operations"
  version: "1.0.0"
  description: >
    Human-in-the-Loop governance for any agent action that is irreversible:
    deleting tenants, users, VMs, or DataCenters; removing users from tenants;
    and purging data collections. The agent must pause and obtain explicit
    approval before executing any such operation.
  author: getraind
  tags: [hitl, governance, destructive, approval, delete, interrupt, safety]

spec:
  interrupts:
    - id: destructive-op-approval
      description: "Approve irreversible / destructive operation before execution"
      trigger: on_tool_call
      applies_to_tool_calls:
        # Portal task tool calls that are tagged destructive
        - tool: getraind-tenants
          operation: tenant.delete
        - tool: getraind-users
          operation: user.delete
        - tool: getraind-groups
          operation: group.user.remove-from-tenant
        - tool: getraind-groups
          operation: group.delete
        - tool: getraind-roles
          operation: role.delete
        - tool: getraind-vm
          operation: vm.delete
        - tool: getraind-datacenter
          operation: datacenter.delete
        - tool: getraind-sap
          operation: sap.delete

      approvers:
        - role: WebDmnAdmin           # Platform domain admins
        - role: WebEntAdmin           # Tenant enterprise admins (for tenant-scoped ops)

      timeout_seconds: 1800           # 30 minutes
      on_timeout: reject
      on_approve:
        resume_with_route: "approved"
        log_approver: true
      on_reject:
        resume_with_route: "rejected"
        notify_requester: true

  # ── Pre-interrupt behaviour ────────────────────────────────────────────────
  pre_interrupt:
    summarise: true                   # agent must produce a plain-English summary
    summary_prompt: >
      Before this operation is submitted for approval, write a concise 2-3
      sentence summary of EXACTLY what will be deleted or removed, why the
      user requested it, and any known downstream impact.

  audit:
    log_all_inputs:        true
    log_all_outputs:       true
    log_approver_identity: true
    retention_days:        365
    immutable:             true

  applies_to_agents: "*"              # applies platform-wide to all agents

usage:
  wiring: |
    AgentFactory reads this primitive and adds matching nodes to
    graph.compile(interrupt_before=[...]) for applicable agent runs.
    The interrupt payload is stored in the MongoDBSaver checkpoint so
    the user can resume from the UI after approving.
---

## HITL: Destructive Operations Governance

Ensures no agent can autonomously delete platform resources. The agent
**must pause** after formulating the delete command and before executing it.

### Covered Operations

| Resource | Operation | Min Approver Role |
|---|---|---|
| Tenant | `tenant.delete` | WebDmnAdmin |
| User | `user.delete` | WebDmnAdmin |
| Group membership | `group.user.remove-from-tenant` | WebEntAdmin |
| Group | `group.delete` | WebEntAdmin |
| Role | `role.delete` | WebEntAdmin |
| VM record | `vm.delete` | WebEntAdmin |
| DataCenter | `datacenter.delete` | WebDmnAdmin |
| SAP resource | `sap.delete` | WebDmnAdmin |

### Approval Flow

```
Agent formulates delete → pause → summary sent to approver →
  ├── Approved → operation executes → audit record written
  └── Rejected/Timeout → operation cancelled → requester notified
```

### Why "reject" on timeout?

Destructive operations default to the safe path — inaction is always safer
than an accidental deletion. Approvers have 30 minutes; expired approvals
must be explicitly resubmitted.
