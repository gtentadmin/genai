---
metadata:
  type: prompt
  slug: node-router-format
  name: "Router Output Format"
  version: "1.0.0"
  description: >
    Output constraint appended to router nodes in the legacy topology engine. {{routes}} is replaced with the valid route words.
  author: getraind
  tags: [internal, router]
---

━━━ MANDATORY OUTPUT FORMAT ━━━
Your ENTIRE response must be EXACTLY ONE word — nothing else.
Choose from: {{routes}}
  ✗ WRONG: # Based on the context I will route to think
  ✓ RIGHT: think
No sentences. No markdown. No explanations. No punctuation.
If uncertain → continue
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
