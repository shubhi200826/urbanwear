# Authentication and RBAC

Human users sign in through `POST /api/login`. Flask stores the username and role in a signed session cookie. The demo roles are:

| Role | Read | Add/Edit | Delete | CSV import/export |
|---|---:|---:|---:|---:|
| Admin | Yes | Yes | Yes | Yes |
| Inventory Manager | Yes | Yes | No | Yes |
| Analyst | Yes | No | No | Export only |

Agent requests use the `X-Agent-Key` header. The key is checked using a constant-time comparison. The current sample MCP tools are read-only and call `/agent/*` endpoints. For production, use per-agent identities, hashed/rotatable credentials, HTTPS, audit logs, rate limits and a proper secrets manager.
