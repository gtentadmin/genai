---

metadata:
  type: tool
  slug: getraind-roles
  name: "Getraind Role & RBAC Management"
  version: "1.0.0"
  description: >
    Manage custom tenant RBAC roles: list, create, update, and delete roles;
    retrieve the microservice/operation catalogue available to a tenant. System
    roles cannot be modified. Cross-tenant edits are blocked. RBAC enforced at the
    portal layer.
  author: getraind
  tags: [roles, rbac, authorization, iam, portal, tenant]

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
          - role.list
          - role.get
          - role.create
          - role.update
          - role.delete
          - role.catalogue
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
    role.list:
      description: "List all custom roles for a tenant, optionally including platform system roles."
      required_params: [tenant]
      params:
        tenant: {type: string, description: "Tenant name"}
        include_system: {type: boolean, description: "Also return IsSystemRole=True roles", required: false, default: True}

    role.get:
      description: "Fetch a single custom role by name within a tenant."
      required_params: [role_name, tenant]
      params:
        role_name: {type: string, description: "Name of the role"}
        tenant: {type: string, description: "Tenant the role belongs to"}

    role.create:
      description: "Create a new custom RBAC role for a tenant. Authorizations are validated against the tenant's SubscribedServices and the MSGroups catalogue."
      required_params: [tenant, created_by]
      params:
        tenant: {type: string, description: "Tenant the role belongs to"}
        created_by: {type: string, description: "Username creating the role"}
        role_data: {type: object, description: "Role definition: {RoleName, Description, Authorizations[]}", required: false}

    role.update:
      description: "Update fields on an existing custom tenant role. System roles and cross-tenant edits are blocked."
      required_params: [role_name, tenant, updated_by]
      params:
        role_name: {type: string, description: "Name of the role to update"}
        tenant: {type: string, description: "Tenant the role belongs to"}
        updated_by: {type: string, description: "Username performing the update"}
        updates: {type: object, description: "Fields to update (e.g. {Description, Authorizations})", required: false}

    role.delete:
      description: "Delete a custom tenant role. Blocked if the role is still assigned to any group."
      required_params: [role_name, tenant]
      params:
        role_name: {type: string, description: "Name of the role to delete"}
        tenant: {type: string, description: "Tenant the role belongs to"}

    role.catalogue:
      description: "Return the microservice + operation catalogue available to a tenant (filtered by SubscribedServices)."
      required_params: [tenant]
      params:
        tenant: {type: string, description: "Tenant name"}

usage:
  node_type: tool_call
  when_to_use:
    - User asks to list, view, or find roles in a tenant
    - User asks to create a new access role with specific permissions
    - User asks what operations or microservices are available to a tenant
    - User asks to update or delete a custom role
    - User asks about RBAC configuration or the authorization catalogue
  not_for:
    - Assigning roles to groups (use getraind-groups with group.role.assign)
    - Keycloak realm-level role management

---

## Getraind Role & RBAC Management

Wraps all `role` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `role.list` | List all custom roles for a tenant, optionally including platform system roles |
| `role.get` | Fetch a single custom role by name within a tenant |
| `role.create` | Create a new custom RBAC role for a tenant |
| `role.update` | Update fields on an existing custom tenant role |
| `role.delete` | Delete a custom tenant role |
| `role.catalogue` | Return the microservice + operation catalogue available to a tenant (filtered by SubscribedServices) |
