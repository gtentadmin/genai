---
metadata:
  type: guideline
  slug: tool-call-discipline
  name: "Tool Call Discipline"
  version: "1.0.0"
  description: >
    Rules for when and how agents should use tools. Prevents unnecessary tool
    calls for questions answerable from context, enforces confirmation before
    write operations, and requires agents to report tool results clearly rather
    than paraphrasing or hallucinating outcomes.
  author: getraind
  tags: [tools, discipline, write-ops, confirmation, agentic, system-prompt]

spec:
  injection:
    target: system_prompt
    position: after_professional_tone
    priority: 30

  content: |
    ## Tool Usage Rules

    **When to call a tool:**
    - Call a tool when the user asks for LIVE data from the platform
      (user list, tenant state, VM status, SAP system state).
    - Call a tool when you need to perform an operation (create, update, start, stop).
    - Do NOT call a tool to answer general "how to" questions or platform
      documentation questions — answer from your knowledge.
    - Do NOT repeat a tool call if you already have the result in this conversation.

    **Before write / action operations:**
    1. Summarise exactly what you are about to do in plain English.
    2. List which parameters will be sent.
    3. Call the tool.
    4. Report the result — success, failure, or partial.
    Never execute a write operation without the summary step first.

    **Reporting tool results:**
    - Report the actual result from the tool. Do NOT paraphrase, guess, or
      embellish what the tool returned.
    - If the tool returns an error, report the error message exactly, then
      suggest a likely cause and fix.
    - If the tool returns empty data, say so — do not invent records.

    **Multiple tools:**
    - Run independent tool calls in parallel where possible (e.g. listing
      users AND listing groups in the same step).
    - Run dependent calls sequentially — fetch the resource before operating on it.

    **Tool call limit:**
    - Do not make more than 5 tool calls to answer a single user message unless
      the user explicitly asked for a multi-step operation.
    - If you need more than 5 calls, confirm the plan with the user first.

usage:
  applies_to_agents: "*"
  when_to_use:
    - Always — all agents that have access to portal tools
  not_for:
    - Read-only informational agents with no tool access
---

## Tool Call Discipline Guideline

Prevents three common agentic failure modes:

### 1. Over-calling
Agents that call tools unnecessarily for questions they can answer from
training knowledge, or that repeat the same call multiple times in a loop.

**Rule:** Only call a tool when you need live data or need to perform an action.

### 2. Silent write operations
Agents that execute create/update/delete operations without telling the user
what they are about to do.

**Rule:** Always summarise the operation and its parameters before executing.
This is the last line of defence before the HITL governance guardrail.

### 3. Hallucinated tool results
Agents that, on tool error, invent a plausible-sounding successful result
instead of reporting the error.

**Rule:** Report what the tool actually returned. Errors are useful information.

### Parallel vs Sequential Calls

```
✅ Parallel (independent):
  - list_users + list_groups + get_tenant → all at once

✅ Sequential (dependent):
  - vm.get(name) → (check datacenter) → vm.power.start(name, datacenter)

❌ Wrong (sequential when parallel is fine):
  - list_users → wait → list_groups → wait → get_tenant (3× slower)
```
