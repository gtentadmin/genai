---
metadata:
  type: skill
  slug: getraind-api-playbook
  name: "Working Efficiently with the Platform API"
  version: "1.0.0"
  description: >
    Patterns for fast, correct API use: list then detail, paging and totals, parallel calls, reading responses, counting, error handling.
  author: getraind
  tags: [getraind, api, performance, patterns]

usage:
  triggers: ["how many", "count", "list all", "compare", "report"]
  when_to_use:
    - Any task needing more than one platform call
    - Counting, listing or comparing records
---

# Working efficiently with the platform API

## Fewer, smarter calls
- Answer from what you already fetched in this conversation instead of calling again.
- Independent lookups go in one step (parallel). Example: tenants, groups and roles for an access review are three calls in the same step.
- Chain only real dependencies: list to find an id, then detail by that id.
- Aim for at most five calls per question. If a task needs more, tell the user the plan first.

## Lists, paging and counts
- Most lists answer as `{"data": ...}`. Paged lists return `items`, `total`, `page`, `pages`, `limit`.
- **To count, ask for one item (`limit=1`) and read `total`.** Do not download every page to count.
- To find one record, use the `search` query parameter if discover shows it, otherwise narrow with other query parameters before reading pages.
- Long lists are cut to about ten items in your view; the cut shows how many more exist. Never claim a full list when the view says more items exist.

## Ids and names
- Take ids exactly from list results. Do not rebuild them from names (SAP ids are SID plus name, e.g. `S4Hs4-2025`, from `/api/sap/short`).
- If a path you built returns "not available", re-read the list before telling the user it is missing.

## Reading answers
- Use only fields that were returned. If a field is empty or absent, say so; never fill gaps from memory.
- Show the user results as short tables or lists with business labels, not raw field names. Never show passwords, tokens or secrets even if present.

## Changes
- Read the current state first, say what will change, then make the change; each change waits for approval.
- After a change, read the record again and report what it now shows.
- Several changes: do them one at a time unless they are clearly independent and the user asked for all.

## Errors
- Quote the platform's message in plain words and suggest the likely cause.
- 401, 403, 404: say once it is not available to the user's account. Do not retry with other routes.
- 5xx or timeouts: retry once, then report it and what you tried.
