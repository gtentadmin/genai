---

metadata:
  type: tool
  slug: getraind-datacenter
  name: "Getraind DataCenter Management"
  version: "1.0.0"
  description: >
    Manage DataCenter (vCenter) records in the Getraind portal: list, view, create,
    update, and delete DataCenter registrations; add and remove host (ESXi) records.
    Credentials for vCenter connections are stored in MongoDB. RBAC-gated at the
    portal layer.
  author: getraind
  tags: [datacenter, vcenter, esxi, infrastructure, vmware, portal, hosts]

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
          - datacenter.list
          - datacenter.get
          - datacenter.create
          - datacenter.update
          - datacenter.delete
          - datacenter.host.add
          - datacenter.host.remove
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
    datacenter.list:
      description: "List all registered DataCenter records."
      required_params: []

    datacenter.get:
      description: "Fetch a single DataCenter record by resource name."
      required_params: [dc_name]
      params:
        dc_name: {type: string, description: "DataCenter ResourceName"}

    datacenter.create:
      description: "Register a new DataCenter (vCenter) record with connection credentials."
      required_params: [resource_name]
      params:
        resource_name: {type: string, description: "Unique name for the DataCenter"}
        type: {type: string, description: "Connector type (e.g. vcenter)", required: false, default: "vcenter"}
        host: {type: string, description: "vCenter host FQDN or IP", required: false}
        user: {type: string, description: "vCenter username", required: false}
        password: {type: string, description: "vCenter password", required: false}
        connector: {type: string, description: "Connector label", required: false}
        location: {type: string, description: "Physical location", required: false}
        description: {type: string, description: "Free-text description", required: false}
        tags: {type: array, description: "String tags", required: false}

    datacenter.update:
      description: "Update metadata fields on an existing DataCenter record."
      required_params: [dc_name]
      params:
        dc_name: {type: string, description: "DataCenter ResourceName"}
        updates: {type: object, description: "Dict of fields to update", required: false}

    datacenter.delete:
      description: "Remove a DataCenter record from MongoDB."
      required_params: [dc_name]
      params:
        dc_name: {type: string, description: "DataCenter ResourceName to delete"}

    datacenter.host.add:
      description: "Add a host/ESXi server record to an existing DataCenter."
      required_params: [dc_name, name]
      params:
        dc_name: {type: string, description: "DataCenter ResourceName"}
        name: {type: string, description: "Host name or FQDN"}
        ip: {type: string, description: "Host IP address", required: false}
        status: {type: string, description: "Initial status", required: false, enum: [unknown, connected, disconnected, maintenance], default: "unknown"}
        cpu_cores: {type: integer, description: "Number of physical cores", required: false}
        memory_gb: {type: integer, description: "RAM in GiB", required: false}

    datacenter.host.remove:
      description: "Remove a host from a DataCenter record."
      required_params: [dc_name, host_name]
      params:
        dc_name: {type: string, description: "DataCenter ResourceName"}
        host_name: {type: string, description: "Name of the host to remove"}

usage:
  node_type: tool_call
  when_to_use:
    - User asks to list or view datacenters or vCenter registrations
    - User asks to register a new datacenter
    - User asks to add or remove a host (ESXi) from a datacenter
    - User asks to update or delete a datacenter record
  not_for:
    - VM management within a datacenter (use getraind-vm)
    - SAP workloads (use getraind-sap)

---

## Getraind DataCenter Management

Wraps all `datacenter` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `datacenter.list` | List all registered DataCenter records |
| `datacenter.get` | Fetch a single DataCenter record by resource name |
| `datacenter.create` | Register a new DataCenter (vCenter) record with connection credentials |
| `datacenter.update` | Update metadata fields on an existing DataCenter record |
| `datacenter.delete` | Remove a DataCenter record from MongoDB |
| `datacenter.host.add` | Add a host/ESXi server record to an existing DataCenter |
| `datacenter.host.remove` | Remove a host from a DataCenter record |
