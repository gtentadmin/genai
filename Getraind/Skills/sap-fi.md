---
metadata:
  type: skill
  slug: sap-fi
  name: "SAP FI (Financial Accounting)"
  version: "1.0.0"
  description: >
    Company codes, G/L accounts, accounting documents, vendor and customer open items.
  author: getraind
  tags: [sap, fi, bapi, tables]

usage:
  triggers: ["ledger", "g/l", "gl account", "journal", "open item", "open items", "company code", "accounting", "fi"]
  when_to_use:
    - Accounting, G/L, open items or company code questions
---

# SAP FI

Load `sap-access` first. Financial data is confidential: answer only what the question needs, never dump ledgers. Amounts come with a currency key; document numbers are 10 digits with leading zeros; fiscal year is `GJAHR`.

## Tables
| Question | Table and fields | Filter example | Status |
|---|---|---|---|
| Company codes | `T001`: BUKRS, BUTXT, WAERS, LAND1 | none | unverified |
| G/L accounts | `SKA1`: SAKNR, KTOPL, KTOKS; texts `SKAT`: SAKNR, KTOPL, SPRAS, TXT50 | `KTOPL = 'YCOA'` | unverified |
| Accounting document headers | `BKPF`: BUKRS, BELNR, GJAHR, BLART, BUDAT, BLDAT, XBLNR, USNAM, WAERS | `BUKRS = '1000' AND GJAHR = '2026'` | unverified |
| Vendor open items | `BSIK`: BUKRS, LIFNR, BELNR, BUDAT, DMBTR, WAERS; cleared `BSAK` | `BUKRS = '1000' AND LIFNR = '0000100001'` | unverified |
| Customer open items | `BSID`: BUKRS, KUNNR, BELNR, BUDAT, DMBTR, WAERS; cleared `BSAD` | `BUKRS = '1000' AND KUNNR = '0000100001'` | unverified |
| Universal journal (S/4HANA) | `ACDOCA`: RLDNR, RBUKRS, GJAHR, BELNR, DOCLN, RACCT, HSL, RHCUR | `RBUKRS = '1000' AND GJAHR = '2026'` | unverified |

In ECC the line items table `BSEG` is a cluster and cannot be read with a table call; use open-item tables or function modules. In S/4HANA, line items come from `ACDOCA`.

## Function modules (read)
| Purpose | Function module | Notes | Status |
|---|---|---|---|
| Company codes | `BAPI_COMPANYCODE_GETLIST` | no parameters | unverified |
| Company code detail | `BAPI_COMPANYCODE_GETDETAIL` | parameter `COMPANYCODEID` | unverified |
| Period balances | `BAPI_GL_ACC_GETPERIODBALANCES` | parameters `COMPANYCODE`, `GLACCT`, `FISCALYEAR`, `CURRENCYTYPE` | unverified |
| Vendor open items | `BAPI_AP_ACC_GETOPENITEMS` | parameters `COMPANYCODE`, `VENDOR`, `KEYDATE` | unverified |
| Customer open items | `BAPI_AR_ACC_GETOPENITEMS` | parameters `COMPANYCODE`, `CUSTOMER`, `KEYDATE` | unverified |

## Changes
Posting or reversing documents (`BAPI_ACC_DOCUMENT_POST`, `BAPI_ACC_DOCUMENT_REV_POST`, and commit) are changes: describe accounts, amounts, currency and posting date in plain words and wait for approval. Never post to a production client unless the user explicitly says so.
