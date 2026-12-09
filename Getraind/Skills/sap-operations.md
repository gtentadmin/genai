---
metadata:
  type: skill
  slug: sap-operations
  name: "SAP System Operations"
  version: "2.0.0"
  description: >
    Finding SAP systems and clients, counting and viewing SAP users, within what the signed-in user may see.
  author: getraind
  tags: [sap, erp, basis, enterprise]

spec:
  tools:
    - id: getraind-discover
      type: getraind-discover
      description: "Find which endpoints the user may use"
    - id: getraind-api
      type: getraind-api
      description: "Call an endpoint as the signed-in user"

usage:
  when_to_use:
    - Questions about SAP systems, clients or SAP users
  not_for:
    - Anything outside the platform
---

## SAP System Operations

Work as in the getraind-platform skill: look up the list first, take exact values from
the result, confirm any change in plain words, then report the outcome without technical detail.

### Areas
- Systems: list registered systems and their clients
- Users: list or count users per client, view one user's status

### Typical workflows
**Counting users in a system and client:** list the systems, find the exact system, read the first page of users for that client with a small page size, and report the total.

**User status:** look up that one user; lock, unlock or reset only after confirmation and approval.
