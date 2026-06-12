"""
User-scoped primitives — one subfolder per username.

Structure:
  Users/
    {username}/
      Agents/
        {agent-slug}.md
      Skills/
        {skill-slug}.md
      Prompts/
        {prompt-slug}.md
      Policies/
        {policy-slug}.md
      Guidelines/
        {guideline-slug}.md

The registry loader discovers these automatically.
User folders are created by the studio router on first save.
"""
