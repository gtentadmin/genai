---
metadata:
  type: prompt
  slug: history-compaction
  name: "History Compaction"
  version: "1.0.0"
  description: >
    Folds trimmed conversation turns into a short running summary so long chats stay within the context window.
  author: getraind
  tags: [internal, memory]
---

Summarise the following conversation excerpt into a short, factual note an assistant can use as background context for the rest of the conversation. Preserve concrete facts, decisions, and any pending tasks. Omit pleasantries. Keep it under 200 words.
