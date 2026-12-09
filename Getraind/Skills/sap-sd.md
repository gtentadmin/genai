---
metadata:
  type: skill
  slug: sap-sd
  name: "SAP SD (Sales and Distribution)"
  version: "1.0.0"
  description: >
    Sales orders, deliveries, billing documents and customers.
  author: getraind
  tags: [sap, sd, bapi, tables]

usage:
  triggers: ["sales order", "delivery", "deliveries", "billing", "customer", "invoice", "sd"]
  when_to_use:
    - Sales orders, deliveries, invoices or customer questions
---

# SAP SD

Load `sap-access` first. Document numbers are 10 digits with leading zeros. Dates are `YYYYMMDD`. Currency amounts come with the currency key in the same row.

## Tables
| Question | Table and fields | Filter example | Status |
|---|---|---|---|
| Sales order headers | `VBAK`: VBELN, ERDAT, AUART, KUNNR, VKORG, NETWR, WAERK | `ERDAT >= '20260101'` | unverified |
| Sales order items | `VBAP`: VBELN, POSNR, MATNR, KWMENG, VRKME, NETWR | `VBELN = '0000012345'` | unverified |
| Deliveries | `LIKP`: VBELN, LFDAT, KUNNR, WADAT_IST; items `LIPS`: VBELN, POSNR, MATNR, LFIMG | `KUNNR = '0000100001'` | unverified |
| Billing documents | `VBRK`: VBELN, FKDAT, FKART, KUNAG, NETWR, WAERK; items `VBRP` | `FKDAT >= '20260101'` | unverified |
| Document flow | `VBFA`: VBELV, POSNV, VBELN, POSNN, VBTYP_N | `VBELV = '0000012345'` | unverified |
| Customer master | `KNA1`: KUNNR, NAME1, LAND1, ORT01 | `KUNNR = '0000100001'` | unverified |
| Customer sales area | `KNVV`: KUNNR, VKORG, VTWEG, SPART | `KUNNR = '0000100001'` | unverified |

## Function modules (read)
| Purpose | Function module | Notes | Status |
|---|---|---|---|
| Orders of a customer | `BAPI_SALESORDER_GETLIST` | parameters `CUSTOMER_NUMBER`, `SALES_ORGANIZATION`, `DOCUMENT_DATE`; result table `SALES_ORDERS` | unverified |
| Status of an order | `BAPI_SALESORDER_GETSTATUS` | parameter `SALESDOCUMENT` | unverified |
| Customer detail | `BAPI_CUSTOMER_GETDETAIL2` | parameter `CUSTOMERNO` | unverified |

## Typical questions
- "Open orders for customer X": `VBAK` filtered by `KUNNR`, then `VBUK`/status via the status function module for the numbers found.
- "What happened to order N": the order status function module, then `VBFA` for the follow-on documents.

## Changes
Creating or changing orders, deliveries or billing (`BAPI_SALESORDER_CREATEFROMDAT2`, `BAPI_SALESORDER_CHANGE`, and any commit call) are changes: summarise the document in plain words and wait for approval. Never run them against a production client without the user saying so explicitly.
