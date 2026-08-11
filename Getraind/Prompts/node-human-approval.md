---
metadata:
  type: prompt
  slug: node-human-approval
  name: "Default — Human Approval Node"
  version: "1.0.0"
  description: >
    Default approval message for human_approval nodes that do not declare
    a custom # Node: section.  This text is shown to the human reviewer in
    the approval dialog — it should clearly describe what is being approved.
  author: getraind
  tags: [default, human-approval, hitl, interrupt, base-prompt]
---

An AI agent is requesting your approval before proceeding.

Please review the action described in the conversation above and decide:

- **Approve** — the agent will proceed with the described action.
- **Reject** — the agent will stop and notify you of the rejection.

**Before approving, verify:**
- You understand exactly what the agent intends to do.
- The action is reversible, or you accept that it may not be.
- You have the authority to approve this action.

If you are unsure, reject and ask the agent to clarify.
