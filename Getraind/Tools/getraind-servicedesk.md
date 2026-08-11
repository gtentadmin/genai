---

metadata:
  type: tool
  slug: getraind-servicedesk
  name: "Getraind Service Desk"
  version: "1.0.0"
  description: >
    Manage IT service desk cases: list open and historical cases, create new support
    tickets, view case details and history, add comments or status updates, and
    close resolved cases. Access is tier-based: own cases for regular users, all
    tenant cases for tenant admins, all cases for global admins. RBAC-gated at the
    portal layer.
  author: getraind
  tags: [servicedesk, itsm, tickets, incidents, support, portal]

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
          - servicedesk.meta
          - servicedesk.list
          - servicedesk.get
          - servicedesk.create
          - servicedesk.add_comment
          - servicedesk.close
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
    servicedesk.meta:
      description: "Return service desk metadata: available categories, priorities, statuses, and the caller's access tier (own / tenant / global)."
      required_params: [username, tenant]
      params:
        username: {type: string, description: "Calling user's username"}
        tenant: {type: string, description: "Caller's active tenant"}
        is_super_admin: {type: boolean, description: "Whether the caller is a platform super-admin", required: false}
        udg_groups: {type: array, description: "Caller's UDG group names", required: false}

    servicedesk.list:
      description: "List service desk cases visible to the caller. Optionally filter by status (Open, In Progress, Pending, Resolved, Closed) and/or priority (Low, Medium, High, Critical)."
      required_params: [username, tenant]
      params:
        username: {type: string, description: "Calling user's username"}
        tenant: {type: string, description: "Caller's active tenant"}
        is_super_admin: {type: boolean, description: "Whether the caller is a platform super-admin", required: false}
        udg_groups: {type: array, description: "Caller's UDG group names", required: false}
        status: {type: string, description: "Filter by case status (leave blank for all)", required: false}
        priority: {type: string, description: "Filter by priority (leave blank for all)", required: false}

    servicedesk.get:
      description: "Fetch a single service desk case by its case reference (e.g. SD-20260605-A3F7), including the full history of comments and status changes."
      required_params: [username, tenant, case_ref]
      params:
        username: {type: string, description: "Calling user's username"}
        tenant: {type: string, description: "Caller's active tenant"}
        is_super_admin: {type: boolean, description: "Whether the caller is a platform super-admin", required: false}
        udg_groups: {type: array, description: "Caller's UDG group names", required: false}
        case_ref: {type: string, description: "Case reference ID (e.g. SD-20260605-A3F7)"}

    servicedesk.create:
      description: "Create a new service desk case (ticket). Title is required; description, category, priority, and assignee are optional."
      required_params: [username, tenant, title]
      params:
        username: {type: string, description: "Calling user's username"}
        tenant: {type: string, description: "Caller's active tenant"}
        is_super_admin: {type: boolean, description: "Whether the caller is a platform super-admin", required: false}
        udg_groups: {type: array, description: "Caller's UDG group names", required: false}
        title: {type: string, description: "Brief summary / title of the issue"}
        description: {type: string, description: "Detailed description of the issue", required: false}
        category: {type: string, description: "Case category: Access | Billing | Technical | Account | General", required: false}
        priority: {type: string, description: "Priority: Low | Medium | High | Critical", required: false}
        assignee: {type: string, description: "Username to assign the case to (optional)", required: false}

    servicedesk.add_comment:
      description: "Add a comment or status update to an existing service desk case. Status and assignee changes require tenant-admin or global-admin access."
      required_params: [username, tenant, case_ref, message]
      params:
        username: {type: string, description: "Calling user's username"}
        tenant: {type: string, description: "Caller's active tenant"}
        is_super_admin: {type: boolean, description: "Whether the caller is a platform super-admin", required: false}
        udg_groups: {type: array, description: "Caller's UDG group names", required: false}
        case_ref: {type: string, description: "Case reference ID (e.g. SD-20260605-A3F7)"}
        message: {type: string, description: "Comment text to add to the case history"}
        entry_type: {type: string, description: "Entry type: 'comment' (default) or 'update' (status/assignee change)", required: false}
        new_status: {type: string, description: "New case status (admin tiers only): Open | In Progress | Pending | Resolved | Closed", required: false}
        new_assignee: {type: string, description: "New assignee username (admin tiers only)", required: false}

    servicedesk.close:
      description: "Close a service desk case. Any user can close their own case; tenant and global admins can close any case in their scope."
      required_params: [username, tenant, case_ref]
      params:
        username: {type: string, description: "Calling user's username"}
        tenant: {type: string, description: "Caller's active tenant"}
        is_super_admin: {type: boolean, description: "Whether the caller is a platform super-admin", required: false}
        udg_groups: {type: array, description: "Caller's UDG group names", required: false}
        case_ref: {type: string, description: "Case reference ID to close (e.g. SD-20260605-A3F7)"}
        message: {type: string, description: "Closing note / resolution summary", required: false}

usage:
  node_type: tool_call
  when_to_use:
    - User asks to list, search, or view service desk cases or tickets
    - User asks to create a new support ticket or incident
    - User asks to add a comment or update the status of a case
    - User asks to close or resolve a service desk case
    - User asks about case priorities, categories, or statuses
  not_for:
    - HANA DB user management (use getraind-db)
    - SAP system lifecycle operations (use getraind-sap)
    - Platform user management (use getraind-users)

---

## Getraind Service Desk

Wraps all `servicedesk` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `servicedesk.meta` | Return service desk metadata: available categories, priorities, statuses, and the caller's access tier (own / tenant / global) |
| `servicedesk.list` | List service desk cases visible to the caller |
| `servicedesk.get` | Fetch a single service desk case by its case reference (e |
| `servicedesk.create` | Create a new service desk case (ticket) |
| `servicedesk.add_comment` | Add a comment or status update to an existing service desk case |
| `servicedesk.close` | Close a service desk case |
