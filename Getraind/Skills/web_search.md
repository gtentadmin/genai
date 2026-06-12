---
metadata:
  type: skill
  slug: web-search
  name: "Web Search"
  version: "1.0.0"
  description: >
    Searches the web using Tavily (primary) with DuckDuckGo as fallback.
    Returns titles and content snippets from the top 5 results.
  author: getraind
  tags: [search, retrieval, web, information]

spec:
  tools:
    - id: web-search
      type: web_search
      config:
        max_results: 5
        cache: true
        ttl: 900

usage:
  node_type: tool_call
  when_to_use:
    - User asks about current events or recent news
    - User asks for facts that may have changed since training cutoff
    - User needs URLs or specific sources
    - User asks "what is the latest..." or "find me..."
  not_for:
    - Questions answerable from training data alone
    - Code generation tasks
    - Math or logic problems
---

## Description

Web Search calls Tavily's AI-optimised search API and returns structured
results. Falls back to DuckDuckGo automatically if Tavily API key is not
configured.

## Output Format

Each result is formatted as: `Title: Content snippet`

Results are injected into `state["context"]` and automatically appended
to the next LLM node's system prompt under "## Retrieved Context".

## Configuration

- `cache: true` — uses NodeOutputCache with 15-minute TTL
- `ttl: 900` — results cached for 15 minutes (web content goes stale)
- `max_results: 5` — top 5 results returned
