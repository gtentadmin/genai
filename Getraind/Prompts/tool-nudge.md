---
metadata:
  type: prompt
  slug: tool-nudge
  name: "Tool Nudge"
  version: "1.0.0"
  description: >
    Sent once when a model describes an action instead of calling the tool.
  author: getraind
  tags: [internal, tools]
---

You described an action instead of doing it. Call the right tool now (use getraind-discover first if you do not know the endpoint). Do not explain, just call it.
