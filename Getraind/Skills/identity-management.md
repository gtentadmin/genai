---
metadata:
  type: skill
  slug: identity-management
  name: "Identity & Access Management"
  version: "1.0.0"
  description: >
    Comprehensive IAM skill for managing the Getraind platform's identity
    layer: users, tenants, UDG groups, and custom RBAC roles. Use this skill
    when the user's request involves managing who has access, to what, and in
    which tenant. All operations are gated by portal RBAC.
  author: getraind
  tags: [iam, identity, users, groups, tenants, roles, rbac, keycloak, portal]

spec:
  tools:
    - id: getraind-users
      type: portal_task
      description: "User lifecycle: list, invite, update, verify users"
    - id: getraind-tenants
      type: portal_task
      description: "Tenant lifecycle: create, update, delete tenants; manage subscriptions"
    - id: getraind-groups
      type: portal_task
      description: "UDG group lifecycle: create groups, enroll/remove users, assign roles"
    - id: getraind-roles
      type: portal_task
      description: "Custom RBAC role lifecycle: create, update, delete roles; view catalogue"

usage:
  node_type: tool_call
  when_to_use:
    - User asks about users, accounts, or who has access to something
    - User asks to invite, add, or remove a person from the platform
    - User asks to create, update, or delete a tenant or organisation
    - User asks about groups, team memberships, or role assignments
    - User asks to set up or modify RBAC permissions for a team
    - User asks "who is in group X?", "create a new tenant", "add alice to DevOps"
    - User asks about the service catalogue or available permissions
  not_for:
    - VM or infrastructure management (use infrastructure-management skill)
    - SAP system management (use sap-operations skill)
    - Authentication flows or session management
---

## Identity & Access Management Skill

Bundles four portal tools that cover the complete Getraind IAM surface:

### Covered Domains

| Domain | Tool | Key Operations |
|---|---|---|
| **Users** | `getraind-users` | list, get, invite, update, verify |
| **Tenants** | `getraind-tenants` | list, create, update, delete, services |
| **Groups** | `getraind-groups` | list, create, add/remove users, assign roles |
| **Roles** | `getraind-roles` | list, create, update, delete, catalogue |

### Typical Workflows

**Onboarding a new team member:**
1. `user.invite` → send invite to email with tenant + group
2. `group.user.add` → enroll user in the appropriate UDG group
3. `group.role.assign` → assign the correct custom role

**Setting up a new tenant:**
1. `tenant.create` → create tenant
2. `group.create` → create initial UDG groups
3. `role.create` → define custom RBAC roles
4. `tenant.services.update` → subscribe to required microservices

**Auditing access:**
1. `user.list` → enumerate users
2. `group.list` → enumerate groups
3. `role.catalogue` → check what operations are available
