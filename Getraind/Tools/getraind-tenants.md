---

metadata:
  type: tool
  slug: getraind-tenants
  name: "Getraind Tenant Management"
  version: "1.0.0"
  description: >
    Manage Getraind tenants: list, view, create, update, and delete tenants; manage
    their subscribed microservices. Creating a tenant also enrolls the creator as
    EntAdmin. Deleting a tenant strips all users and the Keycloak realm. RBAC-gated
    at the portal layer.
  author: getraind
  tags: [tenant, rbac, administration, portal, keycloak]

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
          - tenant.list
          - tenant.get
          - tenant.create
          - tenant.update
          - tenant.delete
          - tenant.services.get
          - tenant.services.update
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
    tenant.list:
      description: "List all tenants visible to the caller. Super-admins see all tenants; tenant admins see only their own."
      required_params: [username]
      params:
        username: {type: string, description: "Calling user's username"}
        is_super_admin: {type: boolean, description: "Whether the caller is a platform super-admin", required: false}

    tenant.get:
      description: "Fetch a single tenant document by name."
      required_params: [tenant_name]
      params:
        tenant_name: {type: string, description: "Name of the tenant to fetch"}

    tenant.create:
      description: "Create a new tenant and enroll the creator as EntAdmin in the new tenant."
      required_params: [tenant_name, created_by]
      params:
        tenant_name: {type: string, description: "Unique tenant identifier (alphanumeric)"}
        display_name: {type: string, description: "Human-readable tenant name", required: false}
        address: {type: string, description: "Tenant's physical address", required: false}
        location: {type: string, description: "Geographic location", required: false}
        created_by: {type: string, description: "Username of the creator"}

    tenant.update:
      description: "Update metadata fields on an existing tenant."
      required_params: [tenant_name, updates]
      params:
        tenant_name: {type: string, description: "Name of the tenant to update"}
        updates: {type: object, description: "Dict of fields to update"}

    tenant.delete:
      description: "Delete a tenant: strip all users, remove UDG groups, and delete the Keycloak realm."
      required_params: [tenant_name]
      params:
        tenant_name: {type: string, description: "Name of the tenant to delete"}

    tenant.services.get:
      description: "Return the list of microservices the tenant is subscribed to."
      required_params: [tenant_name]
      params:
        tenant_name: {type: string, description: "Name of the tenant"}

    tenant.services.update:
      description: "Replace the SubscribedServices list for a tenant (super-admin only)."
      required_params: [tenant_name]
      params:
        tenant_name: {type: string, description: "Name of the tenant"}
        services: {type: array, description: "List of {microservice, ops[]} subscription objects", required: false}

usage:
  node_type: tool_call
  when_to_use:
    - User asks to list or find tenants
    - User asks to create a new tenant
    - User asks to update or delete a tenant
    - User asks what services a tenant is subscribed to
    - User asks to change a tenant's subscribed microservices
  not_for:
    - Managing users within a tenant (use getraind-users)
    - Managing groups within a tenant (use getraind-groups)

---

## Getraind Tenant Management

Wraps all `tenant` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `tenant.list` | List all tenants visible to the caller |
| `tenant.get` | Fetch a single tenant document by name |
| `tenant.create` | Create a new tenant and enroll the creator as EntAdmin in the new tenant |
| `tenant.update` | Update metadata fields on an existing tenant |
| `tenant.delete` | Delete a tenant: strip all users, remove UDG groups, and delete the Keycloak realm |
| `tenant.services.get` | Return the list of microservices the tenant is subscribed to |
| `tenant.services.update` | Replace the SubscribedServices list for a tenant (super-admin only) |
