---
metadata:
  type: skill
  slug: sap-basis
  name: "SAP Basis"
  version: "1.0.0"
  description: >
    Basis and technical administration: users and authorisations, system info, clients, transports, batch jobs, software components.
  author: getraind
  tags: [sap, basis, bapi, tables]

usage:
  triggers: ["transport", "batch job", "authorization", "authorisation", "sap role", "sap user", "release", "kernel", "work process", "locked", "logon", "components"]
  when_to_use:
    - SAP user, role or authorisation questions
    - Transport requests, batch jobs, system release or client information
---

# SAP Basis

Load `sap-access` first for how to call. Entries marked "unverified" have not been tested on a Getraind system; the maintainer sets "verified" with a date after testing.

## Tables (read with a table call)
| Question | Table and fields | Filter example | Status |
|---|---|---|---|
| Which clients exist | `T000`: MANDT, MTEXT, ORT01, CCCATEGORY | none | unverified |
| User status, type, last logon | `USR02`: BNAME, USTYP, UFLAG, GLTGV, GLTGB, TRDAT, ERDAT, ANAME | `BNAME = 'JSMITH'` | unverified |
| Roles of a user | `AGR_USERS`: UNAME, AGR_NAME, FROM_DAT, TO_DAT | `UNAME = 'JSMITH'` | unverified |
| Profiles of a user | `UST04`: BNAME, PROFILE | `BNAME = 'JSMITH'` | unverified |
| Who has a role | `AGR_USERS` | `AGR_NAME = 'Z_ROLE'` | unverified |
| Role definition | `AGR_DEFINE`: AGR_NAME, CREATE_USR, CHANGE_DAT | `AGR_NAME LIKE 'Z%'` | unverified |
| Transport requests | `E070`: TRKORR, TRFUNCTION, TRSTATUS, AS4USER, AS4DATE; text in `E07T`: TRKORR, AS4TEXT | `TRSTATUS = 'D' AND AS4USER = 'JSMITH'` | unverified |
| Batch jobs | `TBTCO`: JOBNAME, JOBCOUNT, STATUS, SDLSTRTDT, SDLUNAME | `STATUS = 'A'` (aborted) | unverified |
| Software components, releases | `CVERS`: COMPONENT, RELEASE, EXTRELEASE | none | unverified |

Codes: `USTYP` A dialog, B system, C communication, L reference, S service. `UFLAG` 0 not locked, 32 locked by administrator (global), 64 locked by administrator, 128 locked after failed logons. `TRSTATUS` D modifiable, R released. `STATUS` of a job: S scheduled, Y ready, R running, F finished, A aborted.
Never read the password fields of `USR02` (see sap-access).

## Function modules
| Purpose | Function module | Notes | Status |
|---|---|---|---|
| System release, host, database | `RFC_SYSTEM_INFO` | read-only, no parameters | unverified |
| Who is logged on now | `TH_USER_LIST` | read-only | unverified |
| User detail | `BAPI_USER_GET_DETAIL` | parameter `USERNAME` | unverified |
| List users | `BAPI_USER_GETLIST` | parameter `MAX_ROWS` | unverified |

## Use the ready-made endpoint instead when it exists
User counts and per-user lock state, work processes, lock, unlock and password reset all have platform endpoints (see sap-access). Use them before raw reads.

## Notes
- Changing users, roles or transports is a change: confirm and wait for approval.
- Do not run operating-system or command-execution function modules.
