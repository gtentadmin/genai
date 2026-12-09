---
metadata:
  type: tool
  slug: sap-rfc
  name: "SAP RFC Caller"
  version: "1.0.0"
  status: "not registered in GTAIF; not available to agents until the NATS RFC bridge is re-enabled"
  description: >
    Executes SAP Remote Function Call (RFC) modules via pyrfc.
    Supports BAPI calls, standard function modules, and custom ZFMs.
    Routes through NATS → on-premise DCAF client → NWRFC SDK → SAP.
  author: getraind
  tags: [sap, rfc, erp, bapi, on-premise, enterprise, dcaf, legacy]

spec:
  callable:
    type: nats_rpc                  # dispatches via NATS → DCAF client → pyrfc
    subject: "dcaf.rfc.request"
    response_subject: "dcaf.rfc.response"
    timeout: 30                     # seconds; long-running BAPIs may need more
  schema:
    inputs:
      function_module:
        type: string
        required: true
        description: "SAP function module name (e.g. BAPI_MATERIAL_GET_LIST)"
      parameters:
        type: object
        required: false
        description: "Import parameters for the function module"
      tables:
        type: object
        required: false
        description: "Table parameters to pass in; also used to receive output tables"
    outputs:
      result:
        type: object
        description: "Export parameters returned by the function module"
      tables:
        type: object
        description: "Output tables returned by the function module"
      return_messages:
        type: array
        description: "SAP RETURN table — entries with type E or A indicate errors"
  config:
    cache: false                    # RFC results should not be cached by default
    max_rows: 1000                  # Row cap on table outputs
    connection_pool: dcaf           # Pool managed by DCAF connexions service

usage:
  node_type: tool_call
  registry_key: sap_rfc
  when_to_use:
    - User asks to read SAP master data (materials, vendors, customers, plants)
    - User asks to create or update SAP transactional data via BAPI
    - User needs to run a SAP report or execute a function module
    - User mentions "SAP", "BAPI", "RFC", "material", "purchase order", "plant"
  not_for:
    - Questions answerable without SAP access
    - File system or web operations
    - Queries about systems other than SAP
  examples:
    - description: "List materials in plant 1000"
      call:
        function_module: BAPI_MATERIAL_GET_LIST
        parameters:
          PLANT: "1000"
    - description: "Get purchase order header and items"
      call:
        function_module: BAPI_PO_GETDETAIL
        parameters:
          PURCHASEORDER: "4500012345"
          ITEMS: "X"
          ACCOUNT: "X"
    - description: "Display vendor details"
      call:
        function_module: BAPI_VENDOR_GETDETAIL
        parameters:
          VENDORNO: "0000100001"
          COMPANY_CODE: "1000"
---

## Description

SAP RFC Caller dispatches RFC requests through the NATS message bus to the
on-premise DCAF client, which executes the call via **pyrfc** against the
configured SAP system using the NWRFC SDK.

Agents in Oracle Cloud never hold SAP credentials. The DCAF client on-premise
owns the connection pool and authenticates to SAP directly.

## Call Flow

```
Agent (GTAIF / Oracle Cloud)
  ↓  NATS: dcaf.rfc.request
DCAF Client (on-premise)
  ↓  pyrfc → SAP NWRFC SDK
SAP Application Server
  ↑  RFC result
DCAF Client
  ↑  NATS: dcaf.rfc.response
Agent
```

## Error Handling

Entries in the `RETURN` table with type `E` (error) or `A` (abort) cause the
tool to surface an error to the calling agent. The agent should relay the SAP
message text to the user verbatim — do not paraphrase error messages.

## Security

- SAP credentials never leave the on-premise network
- All RFC calls are logged by DCAF with username and timestamp
- Rate limiting enforced per NATS subject in connexions config
- `max_rows` prevents accidental large table dumps (default: 1000)
