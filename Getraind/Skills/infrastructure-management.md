---
metadata:
  type: skill
  slug: infrastructure-management
  name: "Infrastructure Management"
  version: "1.0.0"
  description: >
    Virtualisation infrastructure skill covering vCenter DataCenter registrations
    and Virtual Machine lifecycle operations including vCenter power controls
    (start, stop, reboot). Use when the user's request involves compute
    infrastructure, ESXi hosts, or VM power states.
    All operations are RBAC-gated at the portal layer.
  author: getraind
  tags: [infrastructure, vm, vcenter, esxi, vmware, datacenter, compute, portal]

spec:
  tools:
    - id: getraind-vm
      type: portal_task
      description: "VM lifecycle: list, register, update, delete; power on/off/reboot via vCenter"
    - id: getraind-datacenter
      type: portal_task
      description: "DataCenter lifecycle: register vCenters, manage ESXi host records"

usage:
  node_type: tool_call
  when_to_use:
    - User asks about virtual machines, their status, IP, or host location
    - User asks to power on, shut down, or reboot a VM
    - User asks to register or update a vCenter / DataCenter
    - User asks about ESXi hosts in a datacenter
    - User asks "list all VMs", "is VM X running?", "start VM Y"
    - User asks "how many datacenters do we have?", "add a host to DC Z"
  not_for:
    - SAP systems (use sap-operations skill even when SAP runs on VMs)
    - VM provisioning from templates (not yet implemented)
    - Network or storage management
---

## Infrastructure Management Skill

Bundles two portal tools covering virtualisation infrastructure:

### Covered Domains

| Domain | Tool | Key Operations |
|---|---|---|
| **Virtual Machines** | `getraind-vm` | list, get, create, update, delete, power.start/stop/reboot |
| **DataCenters** | `getraind-datacenter` | list, get, create, update, delete, host.add/remove |

### Typical Workflows

**Auditing the environment:**
1. `datacenter.list` → enumerate all registered vCenters
2. `vm.list` → enumerate all registered VMs
3. `vm.get` → drill into specific VM for IP, host, status

**Performing a planned VM reboot:**
1. `vm.get` → confirm VM exists and get datacenter
2. `vm.power.reboot` → dispatch reboot (returns immediately)
3. `vm.get` → poll status after a moment to confirm

**Onboarding a new vCenter site:**
1. `datacenter.create` → register vCenter with credentials
2. `datacenter.host.add` → register each ESXi host
3. `vm.create` → register VM records under the new datacenter

### Power Operation Notes

Power operations (`vm.power.start`, `vm.power.stop`, `vm.power.reboot`)
are **asynchronous** — the API dispatches the command to vCenter and returns
immediately with a confirmation message. Check VM status via `vm.get` after a
brief delay to confirm the operation completed.
