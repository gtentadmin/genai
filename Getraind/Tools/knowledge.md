# What are Tools?

**Tools** are functions that AI agents call during reasoning to interact with the real world — reading data, running commands, querying databases, calling APIs. They are the hands of the agent.

Without tools, an LLM can only reason from its training data. With tools, it can look up live information, take actions, and produce results that are grounded in reality.

---

## How tools work

1. Each tool has a **name**, a **description** (what it does), and an **input schema** (what parameters it accepts)
2. The LLM reads the tool descriptions at the start of every reasoning step
3. When the LLM decides to use a tool, it outputs a structured tool call with the right parameters
4. The framework executes the tool and returns the result to the LLM
5. The LLM reads the result and continues reasoning

The LLM never runs code directly — it instructs the framework to call the tool, and the framework passes the result back.

---

## Tool categories in this platform

**Portal tasks** (`portal_task`) — Platform tasks are reached through getraind-api (`/api/jobs/tasks/{name}/run`); see Platform access below.

**Web search** — Tavily, Brave, DuckDuckGo. Gives the agent live web access.

**Code interpreter** — Execute Python in a sandboxed environment.

**Database** — Query MongoDB, run SQL.

**Shell / SSH** — Run commands on local or remote hosts.

**MCP tools** — Any tool exposed by a connected MCP server.

---

## Platform access

Agents reach the platform through two tools instead of one tool per area:

- **getraind-discover** - lists the endpoints and tasks the signed-in user may use. Built live
  from the portal, so new features appear automatically.
- **getraind-api** - calls an endpoint as the signed-in user. The portal applies that user's
  permissions and scoping, and the AI agent role caps what can be done on top.

Any change pauses for human approval. Code, shell and outbound HTTP tasks are
administrator-only.

---

## Credential safety

**Credentials never appear in tool parameters or results.** When a tool like `shell.sap_host` connects to a SAP system, it resolves credentials internally from the portal's secure credential store. The agent only knows the logical identifier (resource name, SID) — never the password.

---

## When to add a tool to an agent

Add a tool when the agent needs to:

- Look up live data (not from training memory)
- Take an action (start a system, send a request, run a script)
- Verify something against a real source of truth
- Bridge to another system (SAP, vCenter, external API)

Keep tool lists focused — an agent with 2–3 targeted tools is more reliable than one with 20 generic ones.

---

## Adding tools in Designer Studio

1. Open an agent in Designer Studio
2. In the **Tools** section, click **Add Tool**
3. Select from the platform tools listed here, or add an MCP connection in Settings
4. The LLM will automatically learn when and how to call each tool from the description
