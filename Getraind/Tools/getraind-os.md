---

metadata:
  type: tool
  slug: getraind-os
  name: "Getraind OS Operations"
  version: "1.0.0"
  description: >
    Perform remote OS operations on registered Linux hosts via SSH: test SSH
    connectivity, retrieve disk usage, CPU and memory information, and auto-detect
    installed services (SAP, HANA, Docker, nginx) on a host. Credentials are
    resolved from MongoDB — resource_name is the logical identifier, not a hostname.
    RBAC-gated at the portal layer.
  author: getraind
  tags: [os, linux, ssh, monitoring, infrastructure, portal]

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
          - os.check_connectivity
          - os.get_disk
          - os.detect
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
    os.check_connectivity:
      description: "Test SSH connectivity to a registered Linux host. Credentials are resolved from MongoDB by resource_name and os_username. Returns {'SSH connection': 'Success'} or {'SSH connection': '<error>'}."
      required_params: [resource_name, os_username]
      params:
        resource_name: {type: string, description: "OS ResourceName as registered in the portal"}
        os_username: {type: string, description: "OS username to use for the SSH connection (e.g. root)"}

    os.get_disk:
      description: "Retrieve disk filesystem usage on a registered Linux host via SSH (equivalent to `df -Th`). Returns a list of filesystem entries with Filesystem, Type, Size, Used, Avail, UsePercent, and MountedOn fields."
      required_params: [resource_name, os_username]
      params:
        resource_name: {type: string, description: "OS ResourceName as registered in the portal"}
        os_username: {type: string, description: "OS username for the SSH connection (e.g. root)"}

    os.detect:
      description: "Auto-detect installed services and software (SAP, HANA, Docker, nginx) on a registered Linux host via SSH. Discovered SAP and HANA system records are automatically upserted into the portal's SAP and DB collections."
      required_params: [resource_name, os_username]
      params:
        resource_name: {type: string, description: "OS ResourceName (also used as vm_name for DB upsert)"}
        os_username: {type: string, description: "OS username for the SSH connection (e.g. root)"}

usage:
  node_type: tool_call
  when_to_use:
    - User asks to test SSH connectivity to a server
    - User asks about disk usage, CPU, or memory on a host
    - User asks to detect what services are running on a server
    - User asks to auto-discover SAP or HANA systems on a Linux host
  not_for:
    - Windows / RDP operations
    - HANA DB user management (use getraind-db)
    - SAP system lifecycle management (use getraind-sap)
    - VM power operations (use getraind-vm)

---

## Getraind OS Operations

Wraps all `os` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `os.check_connectivity` | Test SSH connectivity to a registered Linux host |
| `os.get_disk` | Retrieve disk filesystem usage on a registered Linux host via SSH (equivalent to `df -Th`) |
| `os.detect` | Auto-detect installed services and software (SAP, HANA, Docker, nginx) on a registered Linux host via SSH |
