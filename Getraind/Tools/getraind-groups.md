---

metadata:
  type: tool
  slug: getraind-groups
  name: "Getraind Group & Membership Management"
  version: "1.0.0"
  description: >
    Manage UDG groups within tenants: list, create, and delete groups; add and
    remove users from groups and tenants; assign and remove custom tenant roles from
    groups. RBAC-gated at the portal layer.
  author: getraind
  tags: [groups, rbac, authorization, iam, portal, tenant]

spec:
  callable:
    type: portal_task
    endpoint: "/api/jobs/tasks/{operation}/run"
    method: POST
    auth: session_cookie
  schema:
    inputs:
      operation:
        type: string
        required: true
        description: "Task name to execute"
        enum:
          - group.list
          - group.get
          - group.create
          - group.delete
          - group.user.add
          - group.user.remove
          - group.user.remove-from-tenant
          - group.role.assign
          - group.role.remove
      params:
        type: object
        required: true
        description: "Operation-specific parameters (see operations below)"
    outputs:
      success:
        type: boolean
      data:
        type: object
      error:
        type: string

  operations:
    group.list:
      description: "List all UDG groups visible to the caller."
      required_params: [username, group]
      params:
        username: {type: string, description: "Calling user's username"}
        group: {type: string, description: "Caller's primary BIG group"}

    group.get:
      description: "Fetch a single UDG group document by name and tenant."
      required_params: [group_name, tenant]
      params:
        group_name: {type: string, description: "Name of the group"}
        tenant: {type: string, description: "Tenant the group belongs to"}

    group.create:
      description: "Create a new UDG group in a tenant with an associated BIG mapping."
      required_params: [group_name, tenant]
      params:
        group_name: {type: string, description: "Name for the new group"}
        tenant: {type: string, description: "Tenant this group belongs to"}
        big: {type: object, description: "BIG role mapping dict (e.g. {WebEntAdmin: ...})", required: false}

    group.delete:
      description: "Delete a UDG group from a tenant."
      required_params: [group_name, tenant]
      params:
        group_name: {type: string, description: "Name of the group to delete"}
        tenant: {type: string, description: "Tenant the group belongs to"}

    group.user.add:
      description: "Add a user to a UDG group and enroll them in the corresponding tenant."
      required_params: [group_name, tenant, username]
      params:
        group_name: {type: string, description: "Target UDG group name"}
        tenant: {type: string, description: "Tenant the group belongs to"}
        username: {type: string, description: "Username to add to the group"}

    group.user.remove:
      description: "Remove a user from a UDG group."
      required_params: [group_name, tenant, username]
      params:
        group_name: {type: string, description: "Target UDG group name"}
        tenant: {type: string, description: "Tenant the group belongs to"}
        username: {type: string, description: "Username to remove"}

    group.user.remove-from-tenant:
      description: "Remove a user from all groups in a tenant and strip their tenant membership."
      required_params: [tenant, username]
      params:
        tenant: {type: string, description: "Tenant to remove the user from"}
        username: {type: string, description: "Username to remove"}

    group.role.assign:
      description: "Assign a custom tenant role to a UDG group."
      required_params: [group_name, role_name, tenant]
      params:
        group_name: {type: string, description: "UDG group name"}
        role_name: {type: string, description: "Custom role name to assign"}
        tenant: {type: string, description: "Tenant context"}

    group.role.remove:
      description: "Remove a custom tenant role from a UDG group."
      required_params: [group_name, role_name, tenant]
      params:
        group_name: {type: string, description: "UDG group name"}
        role_name: {type: string, description: "Custom role name to remove"}
        tenant: {type: string, description: "Tenant context"}

usage:
  node_type: tool_call
  when_to_use:
    - User asks to list or view groups in a tenant
    - User asks to create or delete a group
    - User asks to add or remove a user from a group or tenant
    - User asks to assign or remove a custom role from a group
  not_for:
    - Creating or editing custom roles themselves (use getraind-roles)
    - Keycloak realm-level group management

---

## Getraind Group & Membership Management

Wraps all `group` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `group.list` | List all UDG groups visible to the caller |
| `group.get` | Fetch a single UDG group document by name and tenant |
| `group.create` | Create a new UDG group in a tenant with an associated BIG mapping |
| `group.delete` | Delete a UDG group from a tenant |
| `group.user.add` | Add a user to a UDG group and enroll them in the corresponding tenant |
| `group.user.remove` | Remove a user from a UDG group |
| `group.user.remove-from-tenant` | Remove a user from all groups in a tenant and strip their tenant membership |
| `group.role.assign` | Assign a custom tenant role to a UDG group |
| `group.role.remove` | Remove a custom tenant role from a UDG group |
