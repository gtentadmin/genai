---
metadata:
  type: policy
  slug: autonomous-action-boundaries
  name: "Autonomous Action Boundaries"
  version: "2.0.0"
  description: >
    What agents may do on their own versus what needs a person. Reads run freely,
    every change needs the user's confirmation and an approval step, and a small set
    of powerful capabilities is administrator-only. Matches what the platform enforces.
  author: getraind
  tags: [autonomy, safety, agentic, hitl, boundaries, policy, governance]

spec:
  tiers:
    read:
      behaviour: execute immediately, no confirmation
      examples: [list or view tenants, users, groups, roles, systems, data centers, services, subscriptions]
      enforced_by: "read-only requests are never gated; results are filtered to what the user may see"
    change:
      behaviour: state the change in plain English, wait for "yes", then the platform pauses for approval
      examples: [create, update, assign, start, stop, restart, lock, reset a password, delete]
      enforced_by: "any non-read request, or an operation whose name implies delete/stop/restart/lock/password/assign/drop/kill/truncate/wipe, triggers the approval step in code"
    administrator_only:
      behaviour: only platform administrators can use these, always with approval
      examples: [running code, shell commands, outbound HTTP requests, network checks]
      enforced_by: "the portal refuses these unless the signed-in user is a platform administrator"

  identity:
    acts_as: "the signed-in user, in their default tenant"
    ceiling: "the AI agent service role - an extra limit on top of the user's own rights"
    never: [other tenants, authentication, secrets storage, service accounts, job scheduling, platform settings]

  defaults:
    unknown_operation: treat as "change"
    agent_cannot_widen_its_own_rights: true

  applies_to_agents: "*"
---

## Autonomous Action Boundaries Policy

```
Agent wants to act
      |
      +-- read-only?  ---------------- yes -> run now
      |
      +-- changes something? --------- yes -> explain, user says yes -> approval step -> run
      |
      +-- code / shell / outbound http? yes -> administrators only (+ approval)
```

**Fail safe:** anything not clearly a read is treated as a change.

**Speed for reads:** never ask permission to list or view; that is friction.

**Two independent limits:** the portal applies the signed-in user's own permissions
and scoping, and the AI agent role caps what any agent can do on top of that.

Revision note (2.0): replaced the retired per-area operation names with the behaviours
the platform actually enforces; removed the unenforced per-role overrides.
