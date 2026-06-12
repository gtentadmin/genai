---

metadata:
  type: tool
  slug: getraind-http
  name: "HTTP / HTTPS Requests"
  version: "1.0.0"
  description: >
    Make HTTP/HTTPS requests: GET, POST, PUT, PATCH, DELETE, and file downloads.
    Supports custom headers, query params, JSON/form/text bodies, basic/bearer/API-
    key authentication, SSL control, redirects, and timeout. Designed for workflow
    automation, webhook delivery, and API integration.
  author: getraind
  tags: [http, https, rest, api, download, webhook, automation]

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
          - http.get
          - http.post
          - http.put
          - http.patch
          - http.delete
          - http.request
          - http.download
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
    http.get:
      description: "Send an HTTP GET request and return status code, headers, and parsed response body."
      required_params: [url]
      params:
        url: {type: string, description: "Target URL (http:// or https://)"}
        headers: {type: object, description: "Additional request headers as a key/value object", required: false}
        params: {type: object, description: "URL query parameters as a key/value object", required: false}
        auth_type: {type: string, description: "Auth type: none | basic | bearer | api_key", required: false, enum: [none, basic, bearer, api_key], default: "none"}
        auth_username: {type: string, description: "Username (for basic auth)", required: false}
        auth_password: {type: string, description: "Password (for basic auth)", required: false}
        auth_token: {type: string, description: "Token (for bearer or api_key auth)", required: false}
        auth_header: {type: string, description: "Header name for api_key auth (default: X-API-Key)", required: false, default: "X-API-Key"}
        timeout: {type: integer, description: "Request timeout in seconds", required: false, default: 30}
        verify_ssl: {type: boolean, description: "Verify SSL certificate (default: true)", required: false, default: True}
        follow_redirects: {type: boolean, description: "Follow HTTP redirects (default: true)", required: false, default: True}

    http.post:
      description: "Send an HTTP POST request with a JSON body, form data, or raw text. Returns status, headers, and response body."
      required_params: [url]
      params:
        url: {type: string, description: "Target URL (http:// or https://)"}
        body_json: {type: object, description: "JSON body to send (sets Content-Type: application/json)", required: false}
        body_form: {type: object, description: "Form fields to send (sets Content-Type: application/x-www-form-urlencoded)", required: false}
        body_text: {type: string, description: "Raw text body to send", required: false}
        headers: {type: object, description: "Additional request headers as a key/value object", required: false}
        params: {type: object, description: "URL query parameters", required: false}
        auth_type: {type: string, description: "Auth type: none | basic | bearer | api_key", required: false, enum: [none, basic, bearer, api_key], default: "none"}
        auth_username: {type: string, description: "Username (for basic auth)", required: false}
        auth_password: {type: string, description: "Password (for basic auth)", required: false}
        auth_token: {type: string, description: "Token (for bearer or api_key auth)", required: false}
        auth_header: {type: string, description: "Header name for api_key auth (default: X-API-Key)", required: false, default: "X-API-Key"}
        timeout: {type: integer, description: "Request timeout in seconds", required: false, default: 30}
        verify_ssl: {type: boolean, description: "Verify SSL certificate (default: true)", required: false, default: True}
        follow_redirects: {type: boolean, description: "Follow HTTP redirects (default: true)", required: false, default: True}

    http.put:
      description: "Send an HTTP PUT request with a JSON body, form data, or raw text."
      required_params: [url]
      params:
        url: {type: string, description: "Target URL (http:// or https://)"}
        body_json: {type: object, description: "JSON body", required: false}
        body_form: {type: object, description: "Form fields", required: false}
        body_text: {type: string, description: "Raw text body", required: false}
        headers: {type: object, description: "Additional request headers as a key/value object", required: false}
        params: {type: object, description: "URL query parameters", required: false}
        auth_type: {type: string, description: "Auth type: none | basic | bearer | api_key", required: false, enum: [none, basic, bearer, api_key], default: "none"}
        auth_username: {type: string, description: "Username (for basic auth)", required: false}
        auth_password: {type: string, description: "Password (for basic auth)", required: false}
        auth_token: {type: string, description: "Token (for bearer or api_key auth)", required: false}
        auth_header: {type: string, description: "Header name for api_key auth (default: X-API-Key)", required: false, default: "X-API-Key"}
        timeout: {type: integer, description: "Request timeout in seconds", required: false, default: 30}
        verify_ssl: {type: boolean, description: "Verify SSL certificate (default: true)", required: false, default: True}
        follow_redirects: {type: boolean, description: "Follow HTTP redirects (default: true)", required: false, default: True}

    http.patch:
      description: "Send an HTTP PATCH request with a partial JSON body or raw text."
      required_params: [url]
      params:
        url: {type: string, description: "Target URL (http:// or https://)"}
        body_json: {type: object, description: "Partial JSON body", required: false}
        body_text: {type: string, description: "Raw text body", required: false}
        headers: {type: object, description: "Additional request headers as a key/value object", required: false}
        params: {type: object, description: "URL query parameters", required: false}
        auth_type: {type: string, description: "Auth type: none | basic | bearer | api_key", required: false, enum: [none, basic, bearer, api_key], default: "none"}
        auth_username: {type: string, description: "Username (for basic auth)", required: false}
        auth_password: {type: string, description: "Password (for basic auth)", required: false}
        auth_token: {type: string, description: "Token (for bearer or api_key auth)", required: false}
        auth_header: {type: string, description: "Header name for api_key auth (default: X-API-Key)", required: false, default: "X-API-Key"}
        timeout: {type: integer, description: "Request timeout in seconds", required: false, default: 30}
        verify_ssl: {type: boolean, description: "Verify SSL certificate (default: true)", required: false, default: True}
        follow_redirects: {type: boolean, description: "Follow HTTP redirects (default: true)", required: false, default: True}

    http.delete:
      description: "Send an HTTP DELETE request to a URL."
      required_params: [url]
      params:
        url: {type: string, description: "Target URL (http:// or https://)"}
        headers: {type: object, description: "Additional request headers as a key/value object", required: false}
        params: {type: object, description: "URL query parameters", required: false}
        auth_type: {type: string, description: "Auth type: none | basic | bearer | api_key", required: false, enum: [none, basic, bearer, api_key], default: "none"}
        auth_username: {type: string, description: "Username (for basic auth)", required: false}
        auth_password: {type: string, description: "Password (for basic auth)", required: false}
        auth_token: {type: string, description: "Token (for bearer or api_key auth)", required: false}
        auth_header: {type: string, description: "Header name for api_key auth (default: X-API-Key)", required: false, default: "X-API-Key"}
        timeout: {type: integer, description: "Request timeout in seconds", required: false, default: 30}
        verify_ssl: {type: boolean, description: "Verify SSL certificate (default: true)", required: false, default: True}

    http.request:
      description: "Generic HTTP request: any method (GET/POST/PUT/PATCH/DELETE/HEAD/OPTIONS), any body type (json/form/text/none), full auth and header control. Use when the specific method tasks don't cover your case."
      required_params: [url]
      params:
        url: {type: string, description: "Target URL (http:// or https://)"}
        method: {type: string, description: "HTTP method", required: false, enum: [GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS], default: "GET"}
        body_json: {type: object, description: "JSON body (sets Content-Type: application/json)", required: false}
        body_form: {type: object, description: "Form fields (sets Content-Type: application/x-www-form-urlencoded)", required: false}
        body_text: {type: string, description: "Raw text body", required: false}
        headers: {type: object, description: "Additional request headers as a key/value object", required: false}
        params: {type: object, description: "URL query parameters", required: false}
        auth_type: {type: string, description: "Auth type: none | basic | bearer | api_key", required: false, enum: [none, basic, bearer, api_key], default: "none"}
        auth_username: {type: string, description: "Username (for basic auth)", required: false}
        auth_password: {type: string, description: "Password (for basic auth)", required: false}
        auth_token: {type: string, description: "Token (for bearer or api_key auth)", required: false}
        auth_header: {type: string, description: "Header name for api_key auth (default: X-API-Key)", required: false, default: "X-API-Key"}
        timeout: {type: integer, description: "Request timeout in seconds", required: false, default: 30}
        verify_ssl: {type: boolean, description: "Verify SSL certificate (default: true)", required: false, default: True}
        follow_redirects: {type: boolean, description: "Follow HTTP redirects (default: true)", required: false, default: True}

    http.download:
      description: "Download a file from a URL and save it to a local path. Streams the response to avoid loading large files into memory. Returns file size, content-type, and destination path."
      required_params: [url, dest_path]
      params:
        url: {type: string, description: "Target URL (http:// or https://)"}
        dest_path: {type: string, description: "Absolute local path to save the downloaded file"}
        headers: {type: object, description: "Additional request headers as a key/value object", required: false}
        params: {type: object, description: "URL query parameters", required: false}
        auth_type: {type: string, description: "Auth type: none | basic | bearer | api_key", required: false, enum: [none, basic, bearer, api_key], default: "none"}
        auth_username: {type: string, description: "Username (for basic auth)", required: false}
        auth_password: {type: string, description: "Password (for basic auth)", required: false}
        auth_token: {type: string, description: "Token (for bearer or api_key auth)", required: false}
        auth_header: {type: string, description: "Header name for api_key auth (default: X-API-Key)", required: false, default: "X-API-Key"}
        timeout: {type: integer, description: "Download timeout in seconds", required: false, default: 120}
        verify_ssl: {type: boolean, description: "Verify SSL certificate (default: true)", required: false, default: True}
        overwrite: {type: boolean, description: "Overwrite dest_path if it already exists (default: false)", required: false}

usage:
  node_type: tool_call
  when_to_use:
    - User wants to call an external REST API endpoint
    - User wants to download a file from a URL
    - User needs to send data to a webhook
    - A workflow step needs to interact with a web service
    - User wants to make a GET/POST/PUT/PATCH/DELETE request
  not_for:
    - Internal portal API calls (use the task registry directly)
    - WebSocket or long-polling connections
    - Large streaming downloads (use http.download instead)

---

## HTTP / HTTPS Requests

Wraps all `http` tasks in the Getraind Task Registry. Routes to `POST /api/jobs/tasks/{operation}/run` on the portal.

> **Auto-generated** by `app/tools/jobs/generate_primitives.py`.
> Edit `PRIMITIVE_META` in the task module to change group-level metadata.
> Edit `@task` decorators to change per-operation descriptions and params.

## Operations Quick Reference

| Operation | What it does |
|---|---|
| `http.get` | Send an HTTP GET request and return status code, headers, and parsed response body |
| `http.post` | Send an HTTP POST request with a JSON body, form data, or raw text |
| `http.put` | Send an HTTP PUT request with a JSON body, form data, or raw text |
| `http.patch` | Send an HTTP PATCH request with a partial JSON body or raw text |
| `http.delete` | Send an HTTP DELETE request to a URL |
| `http.request` | Generic HTTP request: any method (GET/POST/PUT/PATCH/DELETE/HEAD/OPTIONS), any body type (json/form/text/none), full auth and header control |
| `http.download` | Download a file from a URL and save it to a local path |
