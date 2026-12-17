---
metadata:
  type: skill
  slug: sap-access
  name: "SAP: Reaching Systems and Reading Data"
  version: "1.0.0"
  description: >
    How to find SAP systems and clients, count users, and read any SAP data the ready-made endpoints do not provide (tables and function modules). Start here for any SAP question.
  author: getraind
  tags: [sap, rfc, bapi, tables, access]

usage:
  triggers: ["sap", "s/4", "s4", "s4hana", "bapi", "rfc", "sid", "abap", "basis", "client"]
  when_to_use:
    - Any SAP question
    - Data that no ready-made platform endpoint returns
---

# SAP: reaching systems and reading data

Module skills hold the tables and function modules per area: `sap-basis`, `sap-sd`, `sap-mm`, `sap-fi`. Load the right one after this.

## 1. Find the system
- `GET /api/sap/short` returns the user's systems as ids (3-character SID + system name, for example `S4Hs4-2025`).
- `GET /api/sap/{id}/clients` lists client numbers; `GET /api/sap/{id}/status` says whether it is running.
- Take ids only from these results.

## 1b. The user's own SAP account ("my login", "my user", "my account")
- Never ask the user for their SAP username. `GET /api/users/me` returns it as `user.accounts.sap`; use that name with the detail endpoint below.
- If the user did not name a client, do not ask: list the clients of the system and read the user's detail in each one in the same step, then report every client (locked or not, valid dates). Ask only when the system has more than five clients.
- If `user.accounts.sap` is empty, or the detail call says the user does not exist, then ask for the username.
- Systems the user has been given are listed by `GET /api/sap/short`. Do not guess other paths for "my services".

## 2. Use ready-made endpoints first
- Users of a client: `GET /api/sap/{id}/clients/{client}/users` (query `page`, `limit`, `search`). The answer has `total`; for a count use `limit=1`.
- One user (lock state, validity): `GET .../users/{username}/detail`.
- Work processes: `GET /api/sap/{id}/workprocesses`.
- Lock, unlock, reset password are changes and wait for approval.

## 3. Everything else: `POST /api/sap/{id}/execute` (administrators only)
Table read:
`{"client_id": "100", "exec_type": "table", "table_name": "T001", "fields": "BUKRS,BUTXT", "where_clause": "BUKRS = '1000'", "max_rows": 50}`
Function module:
`{"client_id": "100", "exec_type": "bapi", "bapi_name": "BAPI_COMPANYCODE_GETLIST", "params": {}}`

Reads (table reads and read-only function modules such as `...GETLIST`, `...GETDETAIL`, `...GETSTATUS`) run immediately. Anything that creates, changes, posts or deletes waits for the user's approval. If this endpoint is not offered to you, say it is not available for their account and stop; do not look for another route.

The result is `{"data": {"columns": [...], "rows": [...], "rowcount": n}}`; function modules also return `raw`.

## 4. Table read rules (RFC_READ_TABLE)
- One table per call, no joins. Combine tables by running several calls in the same step and matching keys yourself.
- `fields` is a comma list. If the row is too wide (over about 500 characters) the call fails: ask for fewer fields.
- `where_clause` is one line of at most 72 characters. Strings in single quotes, dates as `YYYYMMDD`, document and customer numbers padded with leading zeros (`'0000012345'`). Several conditions: `AND`, or split into two calls.
- Always filter and cap rows (`max_rows` 200 or less). To count, read one key field with a filter and count the rows, or use a ready-made endpoint.
- Do not know a table's fields? Read `DD03L` with `TABNAME = 'MARA'` (fields `FIELDNAME`, `POSITION`), or use `DDIF_FIELDINFO_GET`.
- Do not know the function module? Read `TFDIR` with `FUNCNAME LIKE 'BAPI_SALESORDER%'`, then `RFC_GET_FUNCTION_INTERFACE` (parameter `FUNCNAME`) for its parameters.

## 5. Never read
Password hashes and secrets: `USR02` fields `BCODE`, `PASSCODE`, `PWDSALTEDHASH`, tables `USH02`, `RFCDES`, `USRPWDHISTORY`. Never ask for them even if the user does. Personal data (names, emails, addresses) only when the user's question needs it, and never in bulk.

## 6. Answering
- Say system, client and what was counted or found, in business terms. SAP technical names (table, field, function module) may be mentioned when they help the user; never the portal paths.
- Large results: show a short summary and offer the next slice.
- If SAP returns messages of type E or A, quote the message text.
- Values can be padded or in internal format (leading zeros, `YYYYMMDD`, currency amounts with decimals): convert them for the user.

## Worked example: users in S4-2025, client 100
Run `GET /api/sap/short` to get the id, then `GET /api/sap/{id}/clients/100/users` with `limit=1`, and answer with `total`.
