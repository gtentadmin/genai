---

metadata:
  type: tool
  slug: getraind-blogs
  name: "Getraind Blog Management"
  version: "1.0.0"
  description: >
    Manage blog posts on the Getraind platform: browse published posts, create and
    edit your own posts, publish or revert to draft, delete posts, and like or
    unlike posts. Posts support Markdown content, tags, categories, cover images,
    and share counters across Twitter, LinkedIn, Facebook, and WhatsApp.
  author: getraind
  tags: [blogs, content, cms, knowledge, portal]

spec:
  callable:
    type: portal_task
    endpoint: "/api/jobs/tasks/{operation}/run"
    method: POST
    auth: session_cookie
  schema:
    inputs:
      operation:
        type: string
        required: true
        description: "Task name to execute"
        enum:
          - blog.explore
          - blog.list_mine
          - blog.get
          - blog.create
          - blog.update
          - blog.delete
          - blog.publish
          - blog.unpublish
          - blog.toggle_like
          - blog.record_share
      params:
        type: object
        required: true
        description: "Operation-specific parameters (see operations below)"
    outputs:
      success:
        type: boolean
      data:
        type: object
      error:
        type: string

  operations:
    blog.explore:
      description: "List published blog posts visible to everyone. Optionally filter by tag or category. Returns paginated results."
      required_params: []
      params:
        page: {type: integer, description: "Page number (1-based)", required: false}
        limit: {type: integer, description: "Items per page (default 20)", required: false}
        tag: {type: string, description: "Filter by tag name", required: false}
        category: {type: string, description: "Filter by category name", required: false}

    blog.list_mine:
      description: "List blog posts authored by the calling user. Optionally filter by status (draft / published / archived)."
      required_params: [username]
      params:
        username: {type: string, description: "Calling user's username (author filter)"}
        status: {type: string, description: "Filter by status: draft | published | archived (blank = all)", required: false}
        page: {type: integer, description: "Page number (1-based)", required: false}
        limit: {type: integer, description: "Items per page (default 20)", required: false}

    blog.get:
      description: "Fetch a single blog post by its blog_id, including full Markdown content."
      required_params: [blog_id]
      params:
        blog_id: {type: string, description: "UUID blog_id of the post to fetch"}

    blog.create:
      description: "Create a new blog post. Status defaults to 'draft'; set status='published' to publish immediately."
      required_params: [username, title, content]
      params:
        username: {type: string, description: "Calling user's username (becomes the author)"}
        author_name: {type: string, description: "Display name for the author", required: false}
        title: {type: string, description: "Post title"}
        content: {type: string, description: "Post body in Markdown"}
        excerpt: {type: string, description: "Short summary shown in listings", required: false}
        tags: {type: array, description: "List of tag strings", required: false}
        category: {type: string, description: "Category: Technology | Tutorial | Case Study | News | Opinion | Product Update | Community | Other", required: false}
        cover_image: {type: string, description: "URL of the cover image", required: false}
        status: {type: string, description: "draft (default) | published", required: false}

    blog.update:
      description: "Update an existing blog post (only the post's author can update it). Only fields provided are changed; omitted fields are left as-is."
      required_params: [username, blog_id]
      params:
        username: {type: string, description: "Calling user's username (must be the post author)"}
        blog_id: {type: string, description: "UUID blog_id of the post to update"}
        title: {type: string, description: "New post title", required: false}
        content: {type: string, description: "New post body in Markdown", required: false}
        excerpt: {type: string, description: "New short excerpt", required: false}
        tags: {type: array, description: "New list of tag strings", required: false}
        category: {type: string, description: "New category", required: false}
        cover_image: {type: string, description: "New cover image URL", required: false}

    blog.delete:
      description: "Delete a blog post (only the post's author can delete it)."
      required_params: [username, blog_id]
      params:
        username: {type: string, description: "Calling user's username (must be the post author)"}
        blog_id: {type: string, description: "UUID blog_id of the post to delete"}

    blog.publish:
      description: "Publish a draft blog post (sets status to 'published' and records published_at)."
      required_params: [username, blog_id]
      params:
        username: {type: string, description: "Calling user's username (must be the post author)"}
        blog_id: {type: string, description: "UUID blog_id of the post to publish"}

    blog.unpublish:
      description: "Revert a published blog post back to draft status."
      required_params: [username, blog_id]
      params:
        username: {type: string, description: "Calling user's username (must be the post author)"}
        blog_id: {type: string, description: "UUID blog_id of the post to unpublish"}

    blog.toggle_like:
      description: "Like or unlike a blog post (idempotent toggle). Returns {liked: true} if the post is now liked, {liked: false} if unliked."
      required_params: [username, blog_id]
      params:
        username: {type: string, description: "Calling user's username"}
        blog_id: {type: string, description: "UUID blog_id of the post to like/unlike"}

    blog.record_share:
      description: "Increment the share counter for a blog post on a given social platform. Valid platforms: twitter, linkedin, facebook, whatsapp."
      required_params: [blog_id, platform]
      params:
        blog_id: {type: string, description: "UUID blog_id of the post being shared"}
        platform: {type: string, description: "Social platform: twitter | linkedin | facebook | whatsapp"}

usage:
  node_type: tool_call
  when_to_use:
    - User asks to list, search, or browse blog posts
    - User asks to create, edit, or delete a blog post
    - User asks to publish or unpublish a post
    - User asks to like or unlike a blog post
    - User asks about blog categories or post analytics
  not_for:
    - Service desk cases (use getraind-servicedesk)
    - Email campaigns or newsletters (use getraind-email)

---

## Getraind Blog Management

Wraps all `blog` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `blog.explore` | List published blog posts visible to everyone |
| `blog.list_mine` | List blog posts authored by the calling user |
| `blog.get` | Fetch a single blog post by its blog_id, including full Markdown content |
| `blog.create` | Create a new blog post |
| `blog.update` | Update an existing blog post (only the post's author can update it) |
| `blog.delete` | Delete a blog post (only the post's author can delete it) |
| `blog.publish` | Publish a draft blog post (sets status to 'published' and records published_at) |
| `blog.unpublish` | Revert a published blog post back to draft status |
| `blog.toggle_like` | Like or unlike a blog post (idempotent toggle) |
| `blog.record_share` | Increment the share counter for a blog post on a given social platform |
