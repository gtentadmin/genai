---

metadata:
  type: tool
  slug: getraind-vm
  name: "Getraind VM Management"
  version: "1.0.0"
  description: >
    Manage virtual machine records and power operations via vCenter: list, view,
    create, update, and delete VM records in MongoDB; power on, power off, or reboot
    VMs through the vCenter API. Power operations run asynchronously in the
    background.
  author: getraind
  tags: [vm, vcenter, vmware, infrastructure, power, portal]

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
          - vm.list
          - vm.get
          - vm.create
          - vm.update
          - vm.delete
          - vm.power.start
          - vm.power.stop
          - vm.power.reboot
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
    vm.list:
      description: "List all registered VM records."
      required_params: []

    vm.get:
      description: "Fetch a single VM record by name."
      required_params: [vm_name]
      params:
        vm_name: {type: string, description: "Name of the VM"}

    vm.create:
      description: "Register a VM record in MongoDB."
      required_params: [name]
      params:
        name: {type: string, description: "VM name (must be unique)"}
        datacenter: {type: string, description: "DataCenter ResourceName this VM belongs to", required: false}
        host: {type: string, description: "Host/ESXi server IP or FQDN", required: false}
        guest_os: {type: string, description: "Guest OS identifier", required: false}
        cpu: {type: integer, description: "Number of vCPUs", required: false}
        ip: {type: string, description: "IP address", required: false}
        status: {type: string, description: "Initial status", required: false, default: "unknown"}
        description: {type: string, description: "Free-text description", required: false}
        tenant: {type: string, description: "Tenant this VM is registered under", required: false, default: "Getraind"}
        tags: {type: array, description: "List of string tags", required: false}

    vm.update:
      description: "Update fields on an existing VM record."
      required_params: [vm_name]
      params:
        vm_name: {type: string, description: "Name of the VM to update"}
        updates: {type: object, description: "Dict of fields to update", required: false}

    vm.delete:
      description: "Remove a VM record from MongoDB."
      required_params: [vm_name]
      params:
        vm_name: {type: string, description: "Name of the VM to delete"}

    vm.power.start:
      description: "Power on a VM via vCenter. The operation runs in a background thread; the task returns immediately."
      required_params: [vm_name]
      params:
        vm_name: {type: string, description: "Name of the VM to power on"}
        datacenter: {type: string, description: "DataCenter ResourceName (used to look up vCenter credentials)", required: false}
        username: {type: string, description: "Calling user (for audit)", required: false}

    vm.power.stop:
      description: "Gracefully shut down a VM via vCenter (guest shutdown). Runs in background."
      required_params: [vm_name]
      params:
        vm_name: {type: string, description: "Name of the VM to stop"}
        datacenter: {type: string, description: "DataCenter ResourceName", required: false}
        username: {type: string, description: "Calling user (for audit)", required: false}

    vm.power.reboot:
      description: "Reboot a VM's guest OS via vCenter. Runs in background."
      required_params: [vm_name]
      params:
        vm_name: {type: string, description: "Name of the VM to reboot"}
        datacenter: {type: string, description: "DataCenter ResourceName", required: false}
        username: {type: string, description: "Calling user (for audit)", required: false}

usage:
  node_type: tool_call
  when_to_use:
    - User asks to list or view VMs
    - User asks to register, update, or delete a VM record
    - User asks to power on, power off, or reboot a VM
    - User asks about VM status or inventory
  not_for:
    - DataCenter or host (ESXi) management (use getraind-datacenter)
    - SAP workloads running on VMs (use getraind-sap)

---

## Getraind VM Management

Wraps all `vm` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `vm.list` | List all registered VM records |
| `vm.get` | Fetch a single VM record by name |
| `vm.create` | Register a VM record in MongoDB |
| `vm.update` | Update fields on an existing VM record |
| `vm.delete` | Remove a VM record from MongoDB |
| `vm.power.start` | Power on a VM via vCenter |
| `vm.power.stop` | Gracefully shut down a VM via vCenter (guest shutdown) |
| `vm.power.reboot` | Reboot a VM's guest OS via vCenter |
