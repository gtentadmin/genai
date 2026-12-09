---
metadata:
  type: skill
  slug: sap-mm
  name: "SAP MM (Materials Management)"
  version: "1.0.0"
  description: >
    Materials, stock, purchase requisitions and orders, vendors, goods movements.
  author: getraind
  tags: [sap, mm, bapi, tables]

usage:
  triggers: ["material", "purchase order", "purchase requisition", "stock", "vendor", "inventory", "goods movement", "mm"]
  when_to_use:
    - Material, stock, purchasing or vendor questions
---

# SAP MM

Load `sap-access` first. Material numbers can have leading zeros (18 characters in ECC, up to 40 in S/4HANA); copy them exactly from earlier results. Quantities come with a unit.

## Tables
| Question | Table and fields | Filter example | Status |
|---|---|---|---|
| Material master | `MARA`: MATNR, MTART, MATKL, MEINS, ERSDA, LVORM | `MTART = 'FERT'` | unverified |
| Material description | `MAKT`: MATNR, SPRAS, MAKTX | `SPRAS = 'E' AND MAKTX LIKE 'PUMP%'` | unverified |
| Plant data | `MARC`: MATNR, WERKS, DISMM, DISPO, BESKZ | `WERKS = '1000'` | unverified |
| Stock per storage location | `MARD`: MATNR, WERKS, LGORT, LABST, INSME, SPEME | `MATNR = '...' AND WERKS = '1000'` | unverified |
| Purchase order header | `EKKO`: EBELN, BUKRS, BSART, LIFNR, BEDAT, EKORG | `LIFNR = '0000100001'` | unverified |
| Purchase order items | `EKPO`: EBELN, EBELP, MATNR, WERKS, MENGE, MEINS, NETPR | `EBELN = '4500012345'` | unverified |
| Purchase requisitions | `EBAN`: BANFN, BNFPO, MATNR, MENGE, WERKS, BADAT | `WERKS = '1000'` | unverified |
| Vendors | `LFA1`: LIFNR, NAME1, LAND1, ORT01 | `LIFNR = '0000100001'` | unverified |
| Goods movement headers / items | `MKPF`: MBLNR, MJAHR, BUDAT; `MSEG`: MBLNR, MJAHR, BWART, MATNR, WERKS, MENGE | `MJAHR = '2026'` | unverified |

In S/4HANA, stock and material documents are held in `MATDOC`; `MARD`, `MKPF` and `MSEG` may be compatibility views with incomplete quantities. Prefer the function modules below for stock.

## Function modules (read)
| Purpose | Function module | Notes | Status |
|---|---|---|---|
| List materials | `BAPI_MATERIAL_GETLIST` | selection by `MATNRSELECTION` / `PLANTSELECTION` tables | unverified |
| Material detail | `BAPI_MATERIAL_GET_DETAIL` | parameters `MATERIAL`, `PLANT` | unverified |
| Availability | `BAPI_MATERIAL_AVAILABILITY` | parameters `MATERIAL`, `PLANT`, `UNIT` | unverified |
| Purchase order | `BAPI_PO_GETDETAIL1` | parameter `PURCHASEORDER` | unverified |
| Vendor detail | `BAPI_VENDOR_GETDETAIL` | parameters `VENDORNO`, `COMPANYCODE` | unverified |

## Changes
Goods movements, purchase orders and material changes (`BAPI_GOODSMVT_CREATE`, `BAPI_PO_CREATE1`, `BAPI_MATERIAL_SAVEDATA`, and `BAPI_TRANSACTION_COMMIT`) are changes: state material, quantity, plant and storage location in plain words, then wait for approval.
