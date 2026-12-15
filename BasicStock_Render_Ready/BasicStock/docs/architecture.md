# Architecture

```mermaid
flowchart TD
  H[Human Admin / Manager / Analyst] --> UI[HTML / CSS / JavaScript Admin UI]
  UI --> API[Flask REST API]
  API --> RBAC[Session Auth + RBAC]
  RBAC --> DB[(SQLite Database)]
  UI --> PROMPT[Rule-based Prompt Handler]
  PROMPT --> API
  AG[External AI Agent] --> JSON[Agent JSON Endpoints]
  JSON --> KEY[Agent API Key Check]
  KEY --> DB
  MCP[MCP Client] --> SERVER[MCP Server]
  SERVER --> JSON
```

The browser communicates with Flask. Flask applies role checks before protected operations and reads/writes SQLite. Agent endpoints expose structured JSON. The MCP server wraps selected read-only agent endpoints as tools.
