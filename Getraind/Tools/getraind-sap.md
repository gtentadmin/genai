---

metadata:
  type: tool
  slug: getraind-sap
  name: "Getraind SAP Resource Management"
  version: "1.0.0"
  description: >
    Manage SAP resource records and perform SAP lifecycle operations: list, view,
    and create SAP resources; start, stop, and restart SAP services; list SAP dialog
    users via RFC. RBAC-gated at the portal layer.
  author: getraind
  tags: [sap, erp, infrastructure, portal, rfc]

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
          - sap.list
          - sap.get
          - sap.create
          - sap.start
          - sap.stop
          - sap.restart
          - sap.users.list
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
    sap.list:
      description: "List SAP resources visible to the caller (short SID+ResourceName compound IDs)."
      required_params: [tenant]
      params:
        tenant: {type: string, description: "Caller's active tenant"}
        is_super_admin: {type: boolean, description: "Whether the caller is a platform super-admin", required: false}
        udg_groups: {type: array, description: "Caller's UDG group names for visibility filtering", required: false}

    sap.get:
      description: "Fetch a single SAP resource document for a specific SID and resource name."
      required_params: [resource_name, sid, tenant]
      params:
        resource_name: {type: string, description: "SAP ResourceName"}
        sid: {type: string, description: "Three-character SAP System ID"}
        tenant: {type: string, description: "Caller's active tenant"}

    sap.create:
      description: "Register a new SAP resource record in MongoDB."
      required_params: [resource_name, tenant]
      params:
        resource_name: {type: string, description: "Unique SAP resource name"}
        tenant: {type: string, description: "Tenant this resource belongs to"}
        sids: {type: array, description: "List of SID sub-documents", required: false}
        accessed_by: {type: array, description: "UDG group names that can access this resource", required: false}
        tags: {type: array, description: "Free-text tags", required: false}

    sap.start:
      description: "Start SAP application and database services via SSH to the SAP host."
      required_params: [sid, resource_name, tenant]
      params:
        sid: {type: string, description: "Three-character SAP System ID"}
        resource_name: {type: string, description: "SAP ResourceName"}
        tenant: {type: string, description: "Caller's active tenant"}
        username: {type: string, description: "Calling user (for audit)", required: false}

    sap.stop:
      description: "Stop SAP application and database services via SSH to the SAP host."
      required_params: [sid, resource_name, tenant]
      params:
        sid: {type: string, description: "Three-character SAP System ID"}
        resource_name: {type: string, description: "SAP ResourceName"}
        tenant: {type: string, description: "Caller's active tenant"}
        username: {type: string, description: "Calling user (for audit)", required: false}

    sap.restart:
      description: "Restart SAP application and database services via SSH to the SAP host."
      required_params: [sid, resource_name, tenant]
      params:
        sid: {type: string, description: "Three-character SAP System ID"}
        resource_name: {type: string, description: "SAP ResourceName"}
        tenant: {type: string, description: "Caller's active tenant"}
        username: {type: string, description: "Calling user (for audit)", required: false}

    sap.users.list:
      description: "List all SAP dialog users for a specific SID using RFC_READ_TABLE."
      required_params: [sid, client, resource_name, tenant]
      params:
        sid: {type: string, description: "Three-character SAP System ID"}
        client: {type: string, description: "SAP logon client (e.g. '800')"}
        resource_name: {type: string, description: "SAP ResourceName"}
        tenant: {type: string, description: "Caller's active tenant"}

usage:
  node_type: tool_call
  when_to_use:
    - User asks to list or view SAP resources
    - User asks to start, stop, or restart a SAP system
    - User asks to list SAP dialog users for a specific SID
    - User asks to register a new SAP resource
  not_for:
    - SAP transaction execution or BAPI calls beyond the listed operations
    - VM or DataCenter management (use getraind-vm or getraind-datacenter)

---

## Getraind SAP Resource Management

Wraps all `sap` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `sap.list` | List SAP resources visible to the caller (short SID+ResourceName compound IDs) |
| `sap.get` | Fetch a single SAP resource document for a specific SID and resource name |
| `sap.create` | Register a new SAP resource record in MongoDB |
| `sap.start` | Start SAP application and database services via SSH to the SAP host |
| `sap.stop` | Stop SAP application and database services via SSH to the SAP host |
| `sap.restart` | Restart SAP application and database services via SSH to the SAP host |
| `sap.users.list` | List all SAP dialog users for a specific SID using RFC_READ_TABLE |
