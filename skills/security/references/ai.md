# AI

Security controls for applications that call LLMs, use RAG, orchestrate agents, or expose MCP servers and tools.

## Untrusted Inputs and Prompt Injection

- **Model Output Is Untrusted**: Treat model responses, structured outputs, and tool-call arguments like user input. Validate every tool argument against a strict schema before executing, and never pass model output directly to SQL, shell commands, `eval`, file paths, or raw HTML.
- **Indirect Prompt Injection**: Treat fetched web pages, emails, calendar events, uploaded documents, database records, and third-party tool outputs as untrusted data that can carry hostile instructions. Separate untrusted content clearly from system instructions, and never let retrieved content trigger privileged actions without code-level checks.
- **Code-Enforced Permissions**: Never treat the system prompt as an access-control boundary. Enforce authentication, authorization, tenant scoping, and action allowlists in server code on every tool call.

## Tools, Side Effects, and Sandboxing

- **Least-Privilege Tools**: Expose only the minimum tools and scopes each workflow needs. Split read-only tools from mutating or external-side-effect tools (such as sending email, charging payment, deleting data, or publishing content), and require explicit confirmation or policy checks in code for high-impact actions.
- **Code and Command Sandboxes**: Run agent-executed code or shell commands inside isolated, ephemeral sandboxes with tight CPU, memory, time, filesystem, and egress limits. Never mount host credentials, production environment variables, or other tenants' files into a sandbox.
- **Agent Fetch Tools (SSRF)**: Apply full SSRF protection to any agent tool that fetches URLs, renders pages, or downloads attachments: allowlist `https:`, block private, loopback, and link-local IP ranges (IPv4 and IPv6), restrict redirects, and cap response size and timeout.
- **Path Safety**: Resolve symlinks and verify that any file path derived from a model or tool argument stays strictly inside an allowlisted sandbox or tenant root directory.

## Multi-Tenancy, Data Isolation, and MCP Auth

- **Context and Secret Hygiene**: Keep API keys, internal credentials, full system prompts, and other users' records out of model contexts and tool error messages.
- **RAG and Memory Isolation**: Partition embeddings, vector searches, and stored memories strictly by tenant and principal at query time (never rely on post-filtering after retrieval or shared unpartitioned indexes). Validate and sanitize documents before indexing.
- **MCP Server Authentication**: Authenticate every MCP client request and bind delegated OAuth or downstream app tokens strictly to the authenticated user or tenant. Never share one cached token across users, validate OAuth `state` and PKCE parameters, and verify `Origin` on HTTP or SSE transports.
- **Tool Description Integrity**: Keep MCP tool schemas and descriptions static and code-controlled so user data cannot alter tool definitions or poison tool selection.

## Resource and Cost Protection

- **Caps and Timeouts**: Enforce per-user and per-tenant rate limits, input and context size caps, output token limits, tool-call budgets, and maximum agent recursion depth so a prompt loop or abusive caller cannot exhaust compute or run up model spend.
