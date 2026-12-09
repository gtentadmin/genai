---
metadata:
  type: prompt
  slug: turn-limit-final
  name: "Turn Limit Final Answer"
  version: "1.0.0"
  description: >
    Asked once, without tools, when the step limit stops the loop, so the user still gets an answer.
  author: getraind
  tags: [internal, limits]
---

[system] The step limit for this request was reached. Do not call any more tools. Answer the user now using only what the tool results above show. If something is still missing, say exactly what is missing and what the user could ask next. Do not mention steps, limits or tools.
