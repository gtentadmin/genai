---
metadata:
  type: skill
  slug: identity-management
  name: "Identity & Access Management"
  version: "2.0.0"
  description: >
    Managing who has access to what: users, tenants, groups and roles, within what the signed-in user may do.
  author: getraind
  tags: [iam, identity, users, groups, tenants, roles, rbac]

spec:
  tools:
    - id: getraind-discover
      type: getraind-discover
      description: "Find which endpoints the user may use"
    - id: getraind-api
      type: getraind-api
      description: "Call an endpoint as the signed-in user"

usage:
  triggers: ["invite", "group", "groups", "role", "roles", "tenant", "tenants", "permission", "permissions", "access"]
  when_to_use:
    - Questions about users, groups, tenants, roles or who has access to something
    - Requests to invite, add or remove people, or change group membership
  not_for:
    - Anything outside the platform
---

## Identity & Access Management

Work as in the getraind-platform skill: look up the list first, take exact values from
the result, confirm any change in plain words, then report the outcome without technical detail.

### Areas
- Users: list, view, invite, update
- Tenants: list, view, services
- Groups: list, view, members, roles
- Roles: list, view

### Typical workflows
**Onboarding someone:** list the groups, confirm the target group, invite the user, add them to the group, confirm each change.

**Auditing access:** list users, then groups, then roles; summarise who has what.
