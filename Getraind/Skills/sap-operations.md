---
metadata:
  type: skill
  slug: sap-operations
  name: "SAP System Operations"
  version: "1.0.0"
  description: >
    Full SAP capability skill: manage SAP resource registrations in the portal,
    trigger lifecycle operations (start/stop/restart) on SAP application and
    database services, list SAP dialog users, and execute raw RFC/BAPI function
    modules. Combines the portal task layer with the NATS→DCAF→pyrfc RFC stack.
  author: getraind
  tags: [sap, erp, abap, rfc, bapi, basis, enterprise, portal, dcaf, nats]

spec:
  tools:
    - id: getraind-sap
      type: portal_task
      description: "SAP portal management: list resources, start/stop/restart SAP, list users"
    - id: sap-rfc
      type: nats_rpc
      description: "Execute raw SAP RFC/BAPI calls via NATS→DCAF→pyrfc→SAP"

usage:
  node_type: tool_call
  when_to_use:
    - User asks to list, find, or view SAP systems or resources
    - User asks to start, stop, or restart an SAP system (SID)
    - User asks to run an RFC or BAPI call against SAP
    - User asks to list SAP users on a system
    - User asks "what SAP systems do we have?", "restart PRD", "call BAPI_MATERIAL_GET_LIST"
    - User asks for SAP transaction data (use RFC for this)
  not_for:
    - VM management of the host running SAP (use infrastructure-management for VM ops)
    - SAP transport management (STMS) — not yet implemented
    - Direct ABAP code execution
---

## SAP System Operations Skill

Bundles two complementary tools for the full SAP operational surface:

### Covered Domains

| Domain | Tool | What it does |
|---|---|---|
| **SAP Portal Resources** | `getraind-sap` | Register/view SAP resources; start/stop/restart services; list users |
| **SAP RFC/BAPI** | `sap-rfc` | Execute any RFC function module via NATS→DCAF→pyrfc |

### When to Use Which Tool

| Scenario | Tool |
|---|---|
| "List our SAP systems" | `getraind-sap` → `sap.list` |
| "Restart PRD on host sap-prd-01" | `getraind-sap` → `sap.restart` |
| "List all users on QAS" | `getraind-sap` → `sap.users.list` |
| "Get material list from PRD" | `sap-rfc` → BAPI_MATERIAL_GET_LIST |
| "Run BAPI_SALESORDER_GETLIST" | `sap-rfc` → direct RFC call |
| "Check order status for order 12345" | `sap-rfc` → BAPI_SALESORDER_GETSTATUS |

### Typical Workflows

**System health check:**
1. `sap.list` → get all registered SAP resources
2. `sap.get` → drill into specific resource for SID details
3. `sap-rfc` with `FUNCTION_EXISTS` or `RFC_PING` → test connectivity

**Planned maintenance:**
1. `sap.stop` → stop SAP on the host
2. *(maintenance window)*
3. `sap.start` → bring SAP back up
4. `sap.users.list` → confirm users can log in (checks RFC connectivity)

### RFC Call Pattern

For RFC calls via `sap-rfc`, always specify:
- `function_module` — exact RFC name (e.g. `BAPI_MATERIAL_GET_LIST`)
- `parameters` — import parameters dict
- `tables` — input/output table parameters dict

The response includes `result` (export params), `tables` (output tables),
and `return_messages` (SAP RETURN table — check for type `E` or `A` entries).
