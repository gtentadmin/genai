---
metadata:
  type: governance
  slug: hitl-sap-writes
  name: "HITL: SAP Changes"
  version: "2.0.0"
  description: >
    Approval requirement for changes to SAP systems and SAP users made through an agent.
    Covered by the platform-wide approval gate; this record adds SAP-specific expectations.
  author: getraind
  tags: [hitl, governance, sap, approval, audit, compliance]

spec:
  covered_by: hitl-destructive-ops
  sap_specific:
    always_state_before_approval: [system, client, user, and what will change]
    never_batch: "approve and run one SAP user change at a time"
    reads_are_free: "listing systems, clients and users needs no approval"
  not_implemented:
    - SAP-specific approver role (sap_admin)
    - 7-year audit retention for SAP writes
    - raw RFC / BAPI execution through agents (the NATS-based RFC tool is not registered)

  applies_to_agents: "*"
---

## HITL: SAP Changes

SAP changes follow the same approval gate as every other change (see
`hitl-destructive-ops`). The earlier version of this record described node names,
approver roles and audit retention that the platform does not implement; they are listed
above as planned items so nobody relies on them.
