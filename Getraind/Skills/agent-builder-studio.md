---
metadata:
  type: skill
  slug: agent-builder-studio
  name: "Agent Builder Studio"
  version: "2.0.0"
  description: >
    Complete reference skill for the AI Agent Builder. Gives the LLM full
    knowledge of the GTAIF runtime model, all available node types, tool
    schemas, state fields, factory compile pipeline, observability hooks,
    and the artifact format required to produce valid agent .md primitives.
    Attach this skill to any agent that needs to design, generate, or modify
    other agents on the platform.
  author: getraind
  tags: [agent-builder, meta-agent, primitives, studio, designer, factory]
  tools:
    - filesystem   # read/write agent artifacts and inspect existing primitives

---

# Agent Builder Studio

This skill gives the LLM everything it needs to produce valid, production-grade
AI agent primitives for the Getraind platform.

---

## 1. GTAIF Runtime Model

When an agent runs inside GTAIF, its execution is modelled as a **LangGraph
StateGraph**. Every node receives the full `AgentState` and returns a dict of
updates. LangGraph merges those updates using reducer functions.

### 1.1 AgentState Fields

| Field | Type | Reducer | Purpose |
|---|---|---|---|
| `messages` | `list[BaseMessage]` | `add_messages` (append) | Conversation history |
| `route` | `str` | replace | Routing signal read by conditional edges |
| `context` | `list[str]` | replace | Retrieved / tool-result snippets injected into LLM prompt |
| `scratchpad` | `list[str]` | append | Per-turn working notes; cleared at start of each llm_agent iteration |
| `notes` | `list[str]` | append | Persistent cross-turn observations; never cleared |
| `reasoning_steps` | `list[str]` | append | Chain-of-thought steps from thinker / evaluator nodes |
| `builder_stage` | `str` | replace | Active Agent Builder stage: requirements \| design \| code \| review \| testing \| evaluation \| output |
| `plan` | `list[str]` | replace | Ordered steps from a planner node |
| `current_step` | `int` | replace | Index into `plan` |
| `tool_results` | `list[dict]` | append | Structured results from portal_task / tool_call nodes. Schema: `{tool, operation, success, data, error}` |
| `error` | `str \| None` | replace | Last recoverable error; cleared on success |
| `approval_pending` | `bool` | replace | True while waiting for HITL approval |
| `approval_granted` | `bool \| None` | replace | True/False after human responds |
| `iteration` | `int` | replace | Incremented by each llm_agent; checked against max_iterations |
| `done` | `bool` | replace | True when agent signals completion |
| `session_id` | `str` | replace | WebSocket session / LangGraph thread_id — **protected** |
| `username` | `str` | replace | Authenticated user; forwarded to portal tool calls — **protected** |
| `agent_slug` | `str` | replace | Slug of the running agent — **protected** |
| `extra` | `dict` | shallow-merge | Arbitrary inter-node payload; used for `tool_call` spec and handoff spec |
| `handoff_to` | `str \| None` | replace | Target sub-agent slug for handoff; cleared after use |
| `handoff_input` | `str \| None` | replace | Task description passed to sub-agent; cleared after use |
| `handoff_result` | `str \| None` | replace | Final AI response from completed sub-agent run |
| `handoff_stack` | `list[dict]` | append | Audit trail — one entry per handoff: `{from_agent, to_agent, task, result, ts}` |
| `node_visits` | `dict` | shallow-merge | Per-node visit counter `{node_id: int}` — managed by framework, do not write directly |
| `tool_allocation` | `dict` | shallow-merge | Dynamic tool restriction: `{allowed: [...], denied: [...]}`. Empty = unrestricted |
| `cache_hit` | `bool` | replace | Set True by cache node on a hit |
| `cache_key` | `str \| None` | replace | SHA-256 key written by cache(read), consumed by cache(write) |
| `awaiting_input` | `bool` | replace | Set True by router on terminal route — signals UI to re-enable text box |

**Protected state fields**: `session_id`, `username`, `agent_slug` — any node update
to these fields is silently dropped by `_safe_updates()`.

### 1.2 How `extra.tool_call` Works

When `llm_agent` or `thinker` routes to `portal_task`, the tool call specification
must be in `state["extra"]["tool_call"]` **OR** embedded anywhere in the last AI
message as a JSON object with a `"tool"` key:

```
tool_call
{"tool": "getraind-users", "operation": "user.list", "params": {"tenant_id": "acme"}}
```

`portal_task` uses two parsing strategies:
1. **Legacy**: skip first line (routing word), parse rest as JSON.
2. **Scan**: walk the entire last AI message and extract the first valid JSON
   object that contains a `"tool"` key — handles multi-paragraph prose responses.

After consuming the spec, `portal_task` clears `extra.tool_call` (writes `None`).

---

## 2. Node Types

All node builder functions live in `factory/nodes.py`. They are registered in
`NODE_BUILDERS` and looked up by `node_cfg["type"]` during `_compile()`.

### 2.1 `llm_agent`

Standard LLM invocation. Reads `messages`, `context`, `notes`, `scratchpad`,
`builder_stage`, and enterprise memory. Appends AI response to `messages`.
Clears `scratchpad` on each iteration.

**Config keys:**

| Key | Default | Description |
|---|---|---|
| `role` | `"executor"` | LLM role: `executor` \| `router` \| `reviewer` \| `planner` |
| `sets_route` | `false` | Extract first word of response → `state["route"]` |
| `router_type` | `""` | Non-empty string implies `sets_route=true` |
| `max_iterations` | `15` | Iteration cap; returns `{done: True, route: "done"}` at limit |
| `valid_routes` | *(platform defaults)* | List of valid route keywords. Falls back to `"continue"` on mismatch |
| `max_visits` | `30` | Per-node visit ceiling (loop protection). Routes `"done"` if exceeded |
| `allowed_tools` | `[]` | Static tool allowlist; overridden by `state["tool_allocation"]` if set |

**Default `valid_routes`** (applied when list is empty or omitted):
```
continue, read, think, done, end, retry,
approved, rejected,
tool_call, execute, search, next,
retrieve, validate, evaluate, memory, hitl,
cache, cache_hit, cache_miss,
synthesize, handoff, remember
```

**Routing (router nodes — `sets_route: true`):**

1. **Heuristic fast-path** (no LLM call, Python-only):
   - Last AI message contains filesystem JSON → `read`
   - Last AI message contains memory JSON → `remember`
   - Last AI text has "all requirements are confirmed" + "ready to generate" → `think`
   - Last AI text has "artifact" + ("written" / "saved" / "created") → `done`
   - Last human message contains "stop", "quit", "exit", "cancel", "abort" → `end`
   - Otherwise → `continue` (the most common conversational path)

2. **LLM fallback**: called only for special-signal cases not caught by the heuristic.
   Output is constrained to a single word via a mandatory format instruction.

**Terminal routes** (`continue`, `done`, `end`) set `state["awaiting_input"] = True`
so the WebSocket layer re-enables the text box immediately.

**Enterprise memory**: if `_memory_store` is configured, `llm_agent` injects
semantically relevant episodes from past sessions into the system prompt under
`## Enterprise Memory` (async, non-blocking).

---

### 2.2 `thinker`

Chain-of-thought reasoning node with **ReAct tool-call support**.

Forces structured output:

```xml
<reasoning>
Step 1: State what you know
Step 2: Identify the first unknown that blocks your conclusion
Step 3: Decide — call a tool or conclude?
</reasoning>
<note>Key observation worth persisting across turns</note>
<conclusion>continue|done|retry|tool_call|approved</conclusion>

<!-- Include ONLY when conclusion is tool_call -->
<tool_call>
{"tool": "<tool_name>", "operation": "<operation>", "params": {<key>: <value>}}
</tool_call>
```

Writes:
- `<reasoning>` → `reasoning_steps`
- `<note>` → `notes`
- `<conclusion>` → `route`
- `<tool_call>` JSON → `extra["tool_call"]` (consumed by `portal_task`)
- Remaining text → `scratchpad`

**ReAct loop**: when `<conclusion>` is `tool_call` and `<tool_call>` is present,
the thinker writes the spec to `extra` and routes to `portal_task`. After the
tool result lands in `context`, the thinker is invoked again with the enriched
context to continue reasoning.

If `<conclusion>` is `tool_call` but `<tool_call>` block is absent, the node
falls back to `route = "continue"` to avoid a hard loop.

A full tool manifest listing every available portal and web-search tool is
automatically prepended to the thinker's system prompt at compile time.

If tags are absent, falls back to first-word routing (same as `llm_agent`).

---

### 2.3 `evaluator`

Self-evaluation node. Forces structured output:

```xml
<verdict>approved|retry|done</verdict>
<feedback>Reason for verdict</feedback>
<note>Insight for downstream nodes</note>
```

Writes `<feedback>` + `<note>` → `notes`. Sets `route` from `<verdict>`.
Default route on max_iterations: `approved` (to avoid deadlock).

---

### 2.4 `portal_task`

Infrastructure dispatcher. Resolves tool call spec from `extra["tool_call"]`
or by scanning the last AI message for a JSON object with a `"tool"` key.
Writes to `tool_results` and `context`. Sets `error` on failure.

**No config keys** — tool name and operation come from the call spec at runtime.

**Spec format:**
```json
{"tool": "getraind-users", "operation": "user.list", "params": {"tenant_id": "acme"}}
```

On success: context entry is `[{tool}/{operation}] Success: {data[:500]}`.
On filesystem read: context entry is `[filesystem/filesystem.read] File content:\n{content}`.
On failure: sets `state["error"]`; writes an error entry to `tool_results`.

---

### 2.5 `tool_call`

Single web-search tool invocation node. Uses last human message as query.
Results are appended to `state["context"]`.

**Config keys** (nested under `config:` in topology YAML):

| Key | Default | Description |
|---|---|---|
| `tool` | `"web_search"` | Tool name from TOOL_REGISTRY |
| `cache` | `false` | Enable NodeOutputCache |
| `ttl` | `3600` | Cache TTL in seconds |

---

### 2.6 `rag_retriever`

Vector retrieval from DocumentStore.

**Config keys** (nested under `config:`):

| Key | Default | Description |
|---|---|---|
| `top_k` | `5` | Number of chunks to retrieve |

---

### 2.7 `human_approval`

Suspends the graph with an `interrupt()`. Resumes when the user approves or
rejects via the WebSocket `approval` message. Sets `route` to `"approved"` or
`"rejected"`. Node's system prompt text is the approval message shown to the user.

The node id **must** be listed in `topology.interrupt_before` for LangGraph to
suspend correctly.

---

### 2.8 `handoff`

**Multi-agent delegation node.** Invokes a named sub-agent as a single-shot
stateless run (no checkpointer), waits for completion, and returns the result.

The orchestrator `llm_agent` writes to `state["extra"]` before routing `"handoff"`:
```json
{"agent_slug": "sap-assistant", "task": "Find all open POs for vendor 1000"}
```

After the sub-agent completes:
- `handoff_result` ← last AI message from sub-agent (available to next node)
- `handoff_stack` ← audit entry appended: `{from_agent, to_agent, task, result, ts}`
- `context` ← `["[Sub-agent {slug}]\n{result}"]`
- `handoff_to`, `handoff_input` ← cleared to `None`

**Topology pattern:**
```yaml
conditional_edges:
  - from: orchestrator
    options:
      - condition: handoff
        to: sub_agent_runner   # the handoff node
      - condition: continue
        to: orchestrator

edges:
  - from: sub_agent_runner
    to: orchestrator            # result flows back; orchestrator reads handoff_result
```

---

### 2.9 `validator`

**Binary constraint-checking node.** More focused than `evaluator` — makes a
single approve/reject decision with no chain-of-thought. Uses
`LLMRole.VALIDATOR` (temperature=0, max_tokens=128) for deterministic output.

Expected LLM output:
```xml
<verdict>approved|rejected</verdict>
<reason>One-sentence explanation</reason>
```

Routes: `"approved"` | `"rejected"`. Reason is appended to `state["notes"]`.

**Config keys:**

| Key | Default | Description |
|---|---|---|
| `max_visits` | `30` | Loop protection ceiling — routes `"rejected"` if exceeded |

---

### 2.10 `memory_manager`

**Enterprise memory node.** Performs one of four operations. Always routes `"done"` —
use a static edge to the next node; never use a conditional edge here.

**Config keys** (nested under `config:`):

| Key | Default | Description |
|---|---|---|
| `operation` | `"inject"` | `inject` \| `consolidate` \| `clear` \| `save_fact` |

**Operations:**

| Operation | What it does |
|---|---|
| `inject` | Retrieves semantically relevant episodes from `_memory_store` and writes them to `state["context"]` |
| `consolidate` | Persists the current turn to memory. Also calls `record_agent_built()` if an `ARTIFACT_START…ARTIFACT_END` block is found in messages (records the design pattern enterprise-wide) |
| `clear` | Resets `state["scratchpad"]` to `[]` — use at sub-task boundaries |
| `save_fact` | Parses last AI message for a `{"tool":"memory","operation":"memory.remember","params":{...}}` block and persists the fact to `SemanticMemory` |

Loop protection via `max_visits` (default 30) — routes `"done"` immediately if exceeded.

---

### 2.11 `cache`

**Response cache node.** Two modes controlled by `node_cfg["config"]["mode"]`.

**Config keys** (nested under `config:`):

| Key | Default | Description |
|---|---|---|
| `mode` | `"read"` | `read` \| `write` |
| `ttl` | `3600` | Cache TTL in seconds (write mode only) |

**`read` mode** — computes SHA-256 key from `"{agent_slug}:{human_message[:512]}"`,
looks up `_node_cache`. Routes `"cache_hit"` (injects cached answer into context)
or `"cache_miss"` (continue to expensive path). Writes `cache_key` to state.

**`write` mode** — stores the last AI message under `state["cache_key"]`. Routes `"done"`.

**Topology pattern:**
```yaml
nodes:
  - id: cache_check
    type: cache
    config: {mode: read, ttl: 1800}

  - id: executor
    type: llm_agent
    ...

  - id: cache_store
    type: cache
    config: {mode: write}

conditional_edges:
  - from: cache_check
    options:
      - condition: cache_hit
        to: END
      - condition: cache_miss
        to: executor

edges:
  - from: executor
    to: cache_store
  - from: cache_store
    to: END
```

---

## 3. Available Tools

### 3.1 Web Search (TOOL_REGISTRY — used by `tool_call` nodes)

| Tool slug | Description |
|---|---|
| `web_search` | Cascades: Tavily → SerpAPI → DuckDuckGo |
| `tavily_search` | Tavily only |
| `serpapi_search` | SerpAPI only |
| `duckduckgo_search` | DuckDuckGo only (no key required) |

---

### 3.2 Infrastructure Tools (PORTAL_TOOL_REGISTRY — used by `portal_task` nodes)

All portal tools share the call format:
```json
{"tool": "<slug>", "operation": "<operation>", "params": {}}
```

#### getraind-users
| Operation | Key params | Description |
|---|---|---|
| `user.list` | `tenant_id?` | List platform users |
| `user.get` | `user_id` | Get user by ID |
| `user.create` | `username, email, tenant_id` | Create a user |
| `user.update` | `user_id, ...fields` | Update user attributes |
| `user.delete` | `user_id` | Delete user (**destructive** — triggers HITL if governance attached) |
| `user.assign-role` | `user_id, role_id` | Assign a role to user |

#### getraind-tenants
| Operation | Key params | Description |
|---|---|---|
| `tenant.list` | — | List all tenants |
| `tenant.get` | `tenant_id` | Get tenant by ID |
| `tenant.create` | `name, description?` | Create tenant |
| `tenant.update` | `tenant_id, ...fields` | Update tenant |
| `tenant.delete` | `tenant_id` | Delete tenant (**destructive**) |

#### getraind-groups
| Operation | Key params | Description |
|---|---|---|
| `group.list` | `tenant_id?` | List UDG groups |
| `group.get` | `group_id` | Get group |
| `group.create` | `name, tenant_id` | Create a group |
| `group.user.add` | `group_id, user_id` | Add user to group |
| `group.user.remove-from-tenant` | `group_id, user_id` | Remove user (**destructive**) |
| `group.delete` | `group_id` | Delete group (**destructive**) |

#### getraind-roles
| Operation | Key params | Description |
|---|---|---|
| `role.list` | — | List available roles |
| `role.get` | `role_id` | Get role definition |
| `role.create` | `name, permissions[]` | Create custom role |
| `role.delete` | `role_id` | Delete role (**destructive**) |

#### getraind-vm
| Operation | Key params | Description |
|---|---|---|
| `vm.list` | `datacenter_id?` | List VMs |
| `vm.get` | `vm_id` | Get VM details |
| `vm.power_on` | `vm_id` | Power on VM |
| `vm.power_off` | `vm_id` | Power off VM |
| `vm.reboot` | `vm_id` | Reboot VM |
| `vm.snapshot` | `vm_id, name` | Take snapshot |
| `vm.delete` | `vm_id` | Delete VM (**destructive**) |

#### getraind-datacenter
| Operation | Key params | Description |
|---|---|---|
| `datacenter.list` | — | List registered DataCenters |
| `datacenter.get` | `dc_id` | Get DataCenter details |
| `datacenter.register` | `name, vcenter_url, credentials` | Register new DataCenter |
| `datacenter.delete` | `dc_id` | Remove DataCenter (**destructive**) |

#### getraind-sap
| Operation | Key params | Description |
|---|---|---|
| `sap.system.list` | — | List SAP systems |
| `sap.system.get` | `sid` | Get system by SID |
| `sap.rfc_call` | `sid, function_name, params{}` | Call RFC function |
| `sap.table_read` | `sid, table, fields[], where_clause` | Read SAP table |
| `sap.bapi_execute` | `sid, bapi_name, params{}` | Execute BAPI |
| `sap.system.start` | `sid` | Start SAP system |
| `sap.system.stop` | `sid` | Stop SAP system |
| `sap.transport.list` | `sid` | List transports |

#### getraind-shell
| Operation | Key params | Description |
|---|---|---|
| `shell.run` | `host, command, timeout_sec?` | Run shell command on managed host |
| `shell.local` | `command, cwd?, env?` | Run on portal host |
| `shell.remote` | `host, command, port?, user?, key?` | SSH to remote host |

#### getraind-python
| Operation | Key params | Description |
|---|---|---|
| `python.run` | `code, variables?, timeout?` | Execute inline Python |
| `python.script` | `script_path, args?, cwd?` | Run a .py file |
| `python.function` | `module_path, function_name, kwargs?` | Call an importable function |
| `python.remote` | `host, code` | Run Python on remote host via SSH |

#### getraind-http
| Operation | Key params | Description |
|---|---|---|
| `http.get` | `url, headers?, params?` | HTTP GET |
| `http.post` | `url, body?, headers?` | HTTP POST |
| `http.put` | `url, body?, headers?` | HTTP PUT |
| `http.delete` | `url, headers?` | HTTP DELETE |

---

### 3.3 Filesystem Tool (Direct Volume Access)

Used by the Agent Builder to write/read primitive files.
**Base path:** `/app/primitives` (GENAI_PRIMITIVES volume mount).
All paths are relative to this root and validated against path traversal.

| Operation | Key params | Description |
|---|---|---|
| `filesystem.write` | `path, content` | Write or overwrite a file |
| `filesystem.read` | `path` | Read file contents |
| `filesystem.list` | `path` | List directory entries |
| `filesystem.search` | `path, pattern` | Glob search (e.g. `**/*.md`) |
| `filesystem.delete` | `path` | Delete a file |
| `filesystem.mkdir` | `path` | Create directory tree |

**Path conventions:**
```
Getraind/{Type}/{slug}.md          — platform primitives (read-only by convention)
Users/{username}/{Type}/{slug}.md  — user-created primitives (read-write)
```

Types: `Agents`, `Tools`, `Skills`, `Prompts`, `Guardrails`, `Governance`,
`Guidelines`, `Hooks`, `Policies`, `MCP`

---

## 4. Agent Artifact Format

A valid agent `.md` file has this structure:

```
---
<YAML frontmatter>
---

## Agent Description
<prose description>

# Node: <node_id>
<system prompt for this node>

# Node: <another_node_id>
<system prompt>
```

### 4.1 YAML Frontmatter Schema

```yaml
---
metadata:
  type: agent
  slug: my-agent                     # kebab-case, unique per user
  name: "My Agent"
  version: "1.0.0"
  description: >
    One paragraph describing purpose, capabilities, and intended users.
  author: username
  tags: [tag1, tag2]
  created_at: "2026-06-10T00:00:00Z"
  updated_at: "2026-06-10T00:00:00Z"
  template: react                    # react|triage|rag_qa|plan_execute|agent_builder

spec:
  llms:
    - id: primary
      role: executor                 # executor | router | reviewer | planner
      model: llama3.2:3b             # any model in PLATFORM_PRICING
      temperature: 0.7

  tools:
    - id: web-search
      type: web_search
    - id: getraind-users
      type: getraind-users

  skills:                            # optional
    - id: sap-operations

  guardrails:                        # injected as trailing constraint into ALL LLM nodes
    - id: prompt-injection-shield    # ALWAYS include this
    - id: content-safety             # for open-ended user interaction
    - id: pii-filter                 # if handling user data

  guidelines:                        # optional — operational rules appended to all LLM nodes
    - id: response-format

  governance:                        # include for irreversible ops
    - id: hitl-destructive-ops

  hooks:                             # optional
    - id: audit-logger

  observability:
    trace_enabled: true              # always true in production

topology:
  start_node: agent
  interrupt_before: []               # list node ids that pause for human_approval
  nodes:
    - id: agent
      type: llm_agent
      role: executor
      sets_route: true
      max_iterations: 15
      max_visits: 30                 # loop protection (default 30, framework-enforced)
      valid_routes: []               # leave empty to use platform defaults
      allowed_tools: []              # leave empty = unrestricted
      load_skills:                   # pre-inject skill .md files at compile time
        - "Getraind/Skills/sap-operations.md"
      prompt_path: ""                # optional: path to external .md that REPLACES
                                     # the inline # Node: section for this node

    - id: tools
      type: tool_call
      config:
        tool: web_search
        cache: true
        ttl: 900

  edges:
    - from: tools
      to: agent

  conditional_edges:
    - from: agent
      options:
        - condition: tool_call
          to: tools
        - condition: done
          to: END
        - condition: end
          to: END
---
```

### 4.2 Per-Node Config Fields Reference

| Field | Applies to | Description |
|---|---|---|
| `type` | all | Node type string from NODE_BUILDERS |
| `id` | all | Unique node identifier within this agent |
| `role` | llm_agent | LLM role: executor \| router \| reviewer \| planner |
| `sets_route` | llm_agent | Extract first word as route |
| `router_type` | llm_agent | Non-empty implies sets_route=true |
| `max_iterations` | llm_agent, thinker, evaluator | Iteration cap (returns done=True) |
| `max_visits` | any | Visit ceiling per session (default 30, loop protection) |
| `valid_routes` | llm_agent | List of valid route keywords; falls back to "continue" |
| `allowed_tools` | llm_agent | Static tool allowlist; overridden by tool_allocation state |
| `load_skills` | any | Skill file paths to prepend to system prompt at compile time |
| `prompt_path` | any | External .md file path that replaces the inline # Node: prompt |
| `config` | tool_call, rag_retriever, cache, memory_manager | Sub-dict of node-specific keys |

### 4.3 Node Prompt Section Rules

- Each node with `type: llm_agent`, `thinker`, or `evaluator` **must** have a
  matching `# Node: {id}` section (unless `prompt_path` is set — external file
  replaces the inline section).
- `tool_call`, `portal_task`, `rag_retriever`, `human_approval`, `handoff`,
  `validator`, `memory_manager`, and `cache` nodes do not need prompt sections.
- `human_approval` uses the prompt as the approval message displayed to the user.

---

## 5. Guardrail & Governance Slugs

| Slug | Type | When to use |
|---|---|---|
| `prompt-injection-shield` | guardrail | Always — every agent |
| `content-safety` | guardrail | Open-ended user input |
| `hallucination-check` | guardrail | Factual or advice-giving agents |
| `pii-filter` | guardrail | Agents handling user profiles or contact info |
| `hitl-destructive-ops` | governance | Agents that can delete users, VMs, tenants, DCs |
| `hitl-sap-writes` | governance | Agents that write to SAP (transports, config) |
| `audit-logger` | hook | Compliance / regulated environments |
| `observability` | hook | Performance monitoring |
| `rate-limiter` | hook | High-traffic or expensive agents |

---

## 6. Routing Conventions

| Route value | Meaning |
|---|---|
| `done` / `end` | Session complete; graph terminates |
| `continue` | Stay in current loop (most common) |
| `tool_call` | Route to a portal_task node |
| `read` | Route to a filesystem-reading portal_task node |
| `remember` | Route to a memory_manager(save_fact) node |
| `think` | Route to thinker node for deep reasoning |
| `approved` | HITL or evaluator approved |
| `rejected` | HITL rejected; abort or re-prompt |
| `retry` | Evaluator voted to retry |
| `search` | Trigger web search via tool_call node |
| `retrieve` | Route to rag_retriever node |
| `validate` | Route to validator node |
| `evaluate` | Route to evaluator node |
| `memory` | Route to memory_manager(inject) node |
| `hitl` | Route to human_approval node |
| `cache` | Route to cache(read) node |
| `cache_hit` | Cache node output — route to END |
| `cache_miss` | Cache node output — continue to expensive path |
| `synthesize` | Route to a synthesiser/aggregator node |
| `handoff` | Route to handoff node for sub-agent delegation |
| `next` | Advance to next plan step |
| `execute` | Trigger execution node |
| `{node_id}` | Route directly to a named node (triage pattern) |

---

## 7. Agent Builder Stage Machine

When the `architect` node runs with `builder_stage` set, it reads the current
stage and drives the appropriate conversation:

| Stage | What happens | `builder_stage` value |
|---|---|---|
| 1 | Gather requirements | `"requirements"` |
| 2 | Design architecture | `"design"` |
| 3 | Generate YAML + prompts | `"code"` |
| 4 | Review checklist | `"review"` |
| 5 | Define test matrix | `"testing"` |
| 6 | Define success metrics | `"evaluation"` |
| 7 | Write artifacts to disk | `"output"` |

---

## 8. Factory Compilation Pipeline

`AgentFactory._compile(primitive, checkpointer)` converts a `ParsedPrimitive`
into a LangGraph `CompiledStateGraph` in six steps:

### Step 1 — Load agent-level primitives from `spec`

```
spec.guardrails → Getraind/Guardrails/{slug}.md → guardrail_text
spec.guidelines → Getraind/Guidelines/{slug}.md → guideline_text
```

Loaded via `_load_spec_primitives(slugs, ptype_folder)` → `_load_skill_files(paths)`.
YAML frontmatter is stripped; only the markdown body is kept.

### Step 2 — Add nodes

For each entry in `topology.nodes`:

1. **`prompt_path`** (optional): load external file as node system prompt, replacing
   the inline `# Node:` section. Falls back to inline on load failure.
2. **`load_skills`** (optional): prepend listed skill files **before** the node's
   system prompt (skills first → node instructions after).
3. **Guardrails/guidelines**: injected only for LLM-capable types (`llm_agent`,
   `thinker`, `evaluator`) — **appended** as trailing hard constraints.
   Declarative nodes (`portal_task`, `tool_call`, `rag_retriever`, `human_approval`,
   `handoff`, `validator`, `memory_manager`, `cache`) are skipped.
4. Call `NODE_BUILDERS[node_type](node_cfg, prompt)` → async callable.

### Step 3 — Entry point
`graph.add_edge(START, topology["start_node"])`

### Step 4 — Static edges
`graph.add_edge(from, to)` for each `topology.edges` entry.
`"END"` / `"__end__"` map to LangGraph's `END` sentinel.

### Step 5 — Conditional edges
A `_make_router(mapping)` closure reads `state["route"]` and returns the
**condition key** (not the destination value) so LangGraph can map it.
Unknown routes fall back to the first key whose destination is `END`.

### Step 6 — Compile + debug snapshot
`graph.compile(checkpointer, interrupt_before)` → `CompiledStateGraph`.

`_save_debug_snapshot()` writes a runnable Python class file showing the exact
`add_node`/`add_edge` calls and full system prompts to:
- User agents: `{primitives_root}/Users/{username}/.agents/{slug}_{ts}.py`
- Platform agents: `{primitives_root}/Getraind/.agents/session/{slug}_{ts}.py`

### `_load_skill_files(paths)` — resolves and reads skill files

- Relative paths are resolved from the primitives root.
- Absolute paths used as-is.
- Multiple files concatenated with `\n\n---\n\n` separator.
- Non-existent files are skipped with a warning and never block compilation.

### AgentFactory Public API

| Method | Signature | Description |
|---|---|---|
| `get_or_build` | `(slug, username?, checkpointer?)` → CompiledGraph | Build and cache, or return cached compiled graph. Raises `ValueError` if agent not found |
| `invalidate` | `(slug, username?)` | Evict one agent from cache. Called automatically by registry on hot-reload |
| `invalidate_all` | `()` | Clear the entire compiled graph cache |

### AgentFactory Constructor Resources

| Parameter | Purpose |
|---|---|
| `registry` | `PrimitivesRegistry` — resolves agent .md files by slug |
| `gateway` | `LLMGateway` — LLM provider abstraction |
| `node_cache` | `NodeOutputCache` — used by `tool_call` and `cache` nodes |
| `doc_store` | `DocumentStore` — used by `rag_retriever` |
| `traces_collection` | Motor async MongoDB collection for observability traces |
| `memory_store` | `MemoryStore` — enterprise four-layer memory (episodic, semantic, procedural, working) |

---

## 9. Observability — GTAIFCallbackHandler

`GTAIFCallbackHandler` in `factory/hooks.py` is a dual-mode observability hook:
LangChain `AsyncCallbackHandler` + LangGraph `astream_events` processor.

Create one instance **per agent run** (per WebSocket session). Do NOT share across requests.

### Usage (recommended — LangGraph astream_events)

```python
handler = GTAIFCallbackHandler(
    traces_collection=traces,
    session_id=session_id,
    username=username,
    agent_slug=agent_slug,
)
config = {"configurable": {"thread_id": session_id}, "callbacks": [handler]}

async for event in graph.astream_events(state, config, version="v2"):
    await process_stream_event(event, handler)
    # ... stream tokens to WebSocket here ...

summary = await handler.finalize()
# summary has all accumulated metrics
```

### Metrics captured per run

| Metric | Description |
|---|---|
| `ttft_ms` | Time to First Token (ms) |
| `e2e_latency_ms` | Total wall-clock time from start to `finalize()` |
| `total_prompt_tokens` | Cumulative input tokens across all LLM calls |
| `total_completion_tokens` | Cumulative output tokens |
| `total_tokens` | prompt + completion tokens |
| `total_cost_usd` | Estimated cost from PLATFORM_PRICING |
| `llm_calls` | Number of LLM invocations |
| `tool_calls` | Number of tool invocations |
| `node_count` | Number of LangGraph node completions |
| `errors` | Error event count |

### Trace records written to MongoDB

| `event_type` | When | Key fields |
|---|---|---|
| `llm_call` | Per LLM call | model, tokens, cost, TTFT, latency_ms |
| `node_end` | Per node end | node name, latency_ms |
| `tool_end` | Per tool end | tool name, latency_ms |
| `error` | On any error | type, message |
| `run_summary` | At `finalize()` | all accumulated metrics |

### PLATFORM_PRICING (USD / 1K tokens)

Local/Ollama models and all NVIDIA NIM models are free (`$0.0`).

| Model | Input/1K | Output/1K |
|---|---|---|
| `gpt-4o` | $0.0025 | $0.010 |
| `gpt-4o-mini` | $0.00015 | $0.00060 |
| `gpt-4-turbo` | $0.010 | $0.030 |
| `claude-3-5-sonnet` | $0.003 | $0.015 |
| `claude-3-haiku` | $0.00025 | $0.00125 |
| `gemini-2.0-flash` | $0.000075 | $0.00030 |
| `gemini-1.5-pro` | $0.00125 | $0.005 |
| `llama3.2:3b` / `llama3.1:8b` / `mistral:7b` | $0.0 | $0.0 |
| NVIDIA NIM: `deepseek-ai/*`, `meta/llama-3.*`, `mistralai/*`, `qwen/*`, `moonshotai/*`, `google/gemma-*`, `microsoft/phi-4-*`, `nvidia/*`, `stepfun-ai/*`, `sarvam-ai/*`, `zhipuai/*` | $0.0 | $0.0 |

---

## 10. Quick Reference — Writing an Agent File

```python
# Call spec to write an agent artifact:
tool_call_spec = {
    "tool": "filesystem",
    "operation": "filesystem.write",
    "params": {
        "path": f"Users/{username}/Agents/{slug}.md",
        "content": "<full agent .md content>"
    }
}

# Embed in AI message for portal_task node:
response = f"tool_call\n{json.dumps(tool_call_spec)}"
```

**Multi-agent handoff** (orchestrator llm_agent output):
```
handoff
{"agent_slug": "sap-assistant", "task": "Fetch all open purchase orders for vendor 1000"}
```

**Memory fact persistence** (architect llm_agent output):
```
remember
{"tool": "memory", "operation": "memory.remember", "params": {"fact": "User prefers SAP S/4HANA", "fact_type": "preference", "scope": "enterprise", "confidence": 0.9, "tags": ["sap", "preference"]}}
```

---

## 11. Reading Existing Primitives for Reference

Before designing an agent that uses a skill or tool, read the primitive file:

```json
{"tool": "filesystem", "operation": "filesystem.read",
 "params": {"path": "Getraind/Skills/sap-operations.md"}}
```

Or list all available agents:
```json
{"tool": "filesystem", "operation": "filesystem.list",
 "params": {"path": "Getraind/Agents"}}
```

Or search across all primitives:
```json
{"tool": "filesystem", "operation": "filesystem.search",
 "params": {"path": "Getraind", "pattern": "**/*.md"}}
```

---

## 12. Anti-Patterns to Avoid

| Anti-pattern | Correct approach |
|---|---|
| Generating the artifact before all 7 stages are complete | Gate artifact generation behind Stage 3 only |
| Omitting `prompt-injection-shield` | Include in every agent's guardrails |
| Routing to a node that doesn't exist in topology | Verify all route values have matching conditional edge targets |
| Forgetting `max_iterations` on llm_agent | Always set; default is 15 |
| Writing to `Getraind/` instead of `Users/{username}/` | User artifacts always go in the Users namespace |
| Setting `scratchpad` directly in system prompt | Use `notes` for persistent observations; scratchpad is auto-managed |
| Using `allow_unicode=False` in YAML dump | Always use `allow_unicode=True` for agent content |
| Routing `handoff` without writing `extra.agent_slug` + `extra.task` | Always write both keys to `extra` before setting route=handoff |
| Using `validator` for subjective evaluation | Use `evaluator` for nuanced judgement; `validator` is binary only |
| Putting a conditional edge after `memory_manager` | Always use a static edge — memory_manager always routes `"done"` |
| Writing `node_visits`, `session_id`, `username`, `agent_slug` from a node | These are framework-managed; writes are silently dropped by `_safe_updates()` |
| Declaring a tool slug in `spec.tools` that is not in TOOL_REGISTRY or PORTAL_TOOL_REGISTRY | All tool type slugs must match a registered tool function |
| Omitting node id from `interrupt_before` for `human_approval` nodes | Add the node id to `topology.interrupt_before` so LangGraph suspends correctly |
| Using `load_skills` on every node indiscriminately | Only attach skills to nodes that actually use the knowledge — it inflates the context window |
| Forgetting `prompt_path` is relative to the primitives root | Use the same path convention as filesystem.read: `"Getraind/Skills/my-skill.md"` |
