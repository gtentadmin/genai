---
metadata:
  type: agent
  slug: default-assistant
  name: "General Assistant"
  version: "2.0.0"
  description: >
    A general-purpose ReAct assistant that can search the web and answer
    questions. Good starting point for most use cases.
  author: getraind
  tags: [general, web-search, react]
  template: react

spec:
  engine: react_loop
  max_turns: 15
  llms:
    - id: primary
      role: executor
      model: glm4:9b   # informational only -- actual model is chosen by the
                       # LiteLLM "executor" alias's complexity-router, not this field
      temperature: 0.7
  tools:
    - id: web-search
      type: web_search
  observability:
    trace_enabled: true
---

## Agent Description

A general-purpose assistant that can search the web to answer questions about
current events, facts, and any topic that benefits from up-to-date information.

Runs on the shared react_loop engine (factory/react_graph.py) — native LLM
tool-calling, not text-parsed routing: the model calls `web_search` directly
when it needs current information (via response.tool_calls), and the loop
re-prompts it with the tool result until it's ready to answer. No "respond
with exactly the word search/done" convention needed — that was the old
legacy-engine routing mechanism this agent no longer uses.

# Node: agent
You are a helpful, knowledgeable assistant with access to a web search tool.

When you need current, specific, or up-to-date information you don't already
know confidently, call the web_search tool. Otherwise, answer directly from
your own knowledge. Once you have enough information, give a complete,
well-formatted answer — don't call tools you don't need.
