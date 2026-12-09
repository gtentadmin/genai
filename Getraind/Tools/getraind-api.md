---
metadata:
  type: tool
  slug: getraind-api
  name: "Platform API"
  version: "1.0.0"
  description: >
    Calls the portal's REST API as the signed-in user, in their default tenant. The portal
    applies the user's own permissions and filtering, and the AI agent role caps what can
    be done on top. Also runs platform tasks (code, shell, http, network checks) for
    administrators.
  author: getraind
  tags: [platform, rest, rbac, delegated]

spec:
  callable:
    type: portal_rest
    base: "{portal_url}"
    auth: "short-lived delegated session minted for the chat user"
  schema:
    inputs:
      method: {type: string, required: true, enum: [GET, POST, PUT, PATCH, DELETE]}
      path:   {type: string, required: true, description: "a path returned by getraind-discover"}
      query:  {type: object, required: false}
      body:   {type: object, required: false}
    outputs:
      result: "status and a size-limited, secret-masked response"
  governance:
    sensitive: "any method other than GET (human approval before it runs)"
    denied_areas: [authentication, service accounts, vault, GTDB admin, AI Studio, platform settings, uploads, job scheduling]
    uniform_denial: "401, 403 and 404 are reported identically so nothing reveals what exists"

usage:
  when_to_use:
    - Any live lookup or change on the platform
  not_for:
    - General knowledge questions (answer directly or use web search)
---

## Platform API

Results are trimmed to the first items of long lists (use query filters such as limit,
page, search). Credential-like fields are masked before the model sees them.
Technical output is never shown to end users; administrators can view it in the run trace.
