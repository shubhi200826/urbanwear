# BasicStock — E-Commerce Inventory Admin

A small, runnable admin-side inventory management assessment project for a fictional D2C clothing brand, UrbanWear.

## Features
- Admin login with Admin, Inventory Manager and Analyst roles.
- Product create/read/update/delete with role restrictions.
- CSV import/export.
- Inventory dashboard and low-stock list.
- Rule-based prompt console (`show products`, `low stock products`, `dashboard summary`, and `add product | name | sku | category | price | stock`).
- Agent-authenticated JSON endpoints.
- MCP server with three read-only tools.
- Sample CSV, architecture diagram and setup workflow documentation.

## Tech stack
HTML, CSS, vanilla JavaScript, Python Flask, SQLite, CSV, MCP Python SDK.

## Run locally (Windows PowerShell)

### 1. Backend
```powershell
cd backend
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
Backend runs at `http://localhost:5000`. SQLite DB and demo accounts are initialized automatically.

### 2. Frontend
Open `frontend/index.html` in a browser. If your browser blocks local file requests, serve it:
```powershell
cd frontend
py -m http.server 5500
```
Then open `http://localhost:5500`.

### 3. MCP server (second terminal)
```powershell
cd mcp-server
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python server.py
```
The MCP server uses stdio transport. Configure it in an MCP-compatible client using the absolute path to `mcp-server/server.py` and its Python environment.

## Demo credentials
- Admin: `admin` / `admin123`
- Inventory Manager: `manager` / `manager123`
- Analyst: `analyst` / `analyst123`
- Agent API key: `demo-agent-key-change-me`

Change all demo credentials and secrets before deployment. Do not expose demo credentials publicly for a real production system.

## Agent JSON API examples
```bash
curl -H "X-Agent-Key: demo-agent-key-change-me" http://localhost:5000/agent/products
curl -H "X-Agent-Key: demo-agent-key-change-me" http://localhost:5000/agent/inventory/low-stock
curl -H "X-Agent-Key: demo-agent-key-change-me" http://localhost:5000/agent/dashboard
```

## Prompt examples
- `show products`
- `low stock products`
- `dashboard summary`
- `add product | Graphic Tee | UW-101 | Tops | 899 | 10`

## CSV format
Required header: `name,sku,category,price,stock`. Upload `sample-data/inventory.csv` from the Inventory tab.

## Important scope notes
- The prompt layer is deterministic command parsing, not an LLM-powered natural-language agent.
- CSV is implemented; native `.xlsx` import is not included.
- Sales transactions and sales dashboards are not implemented; inventory value is calculated from current stock × price.
- Agent endpoints and MCP tools are read-only.
- The setup prompt is documentation, not an automated Shopify/site provisioning system.
- The sample MCP server uses stdio; it is not remotely hosted.
- This repository is a local demo starter, not a production-ready service. For deployment, add HTTPS, secure cookie settings, CSRF protection, rate limiting, audit logs, migrations, per-agent tokens, and managed database hosting.

## Deployment checklist
Set `SECRET_KEY`, `AGENT_API_KEY`, `DB_PATH` and `PORT` as environment variables. Deploy the Flask backend and frontend on a hosting provider, configure CORS to the exact frontend origin, and use HTTPS. A stdio MCP server generally runs alongside an MCP client; remote hosting requires a compatible transport and deployment setup.


## Deploy on Render (after pushing this repository to GitHub)
1. Push the full project to a public GitHub repository.
2. In Render, choose **New → Blueprint**, connect that repository, and select `render.yaml`.
3. Render will build the Flask app, serve the frontend from the same origin, and mount a persistent disk for SQLite.
4. After deployment, open the generated `https://...onrender.com` URL. Agent JSON endpoints use the same base URL under `/agent`.
5. Copy the generated `AGENT_API_KEY` from the Render environment settings for agent testing. Do not publish it in a public README or form.

The MCP server in this repository uses stdio transport and runs locally from an MCP client; it is not a remotely hosted HTTP MCP endpoint. The free Render plan may not support persistent disks. If persistent storage is unavailable on the selected plan, use a paid disk or switch to a managed PostgreSQL database before relying on stored data.
