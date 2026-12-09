---
metadata:
  type: skill
  slug: infrastructure-management
  name: "Infrastructure Management"
  version: "2.0.0"
  description: >
    Looking at registered data centers, hosts and virtual machines the signed-in user may see.
  author: getraind
  tags: [infrastructure, vm, datacenter, vcenter, esxi]

spec:
  tools:
    - id: getraind-discover
      type: getraind-discover
      description: "Find which endpoints the user may use"
    - id: getraind-api
      type: getraind-api
      description: "Call an endpoint as the signed-in user"

usage:
  triggers: ["datacenter", "data center", "vm", "vms", "vcenter", "host", "hosts", "database", "hana"]
  when_to_use:
    - Questions about data centers, hosts or virtual machines
  not_for:
    - Anything outside the platform
---

## Infrastructure Management

Work as in the getraind-platform skill: look up the list first, take exact values from
the result, confirm any change in plain words, then report the outcome without technical detail.

### Areas
- Data centers: list, view, hosts
- Virtual machines: list, view, status

### Typical workflows
**Overview:** list data centers, then the VMs of the one asked about; give counts and status, no technical ids.

**Power or snapshot changes:** state the VM and the action, wait for yes, then the approval step.
