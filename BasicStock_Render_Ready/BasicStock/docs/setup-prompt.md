# Reusable setup prompt

You are helping configure a small D2C inventory admin system.

Input:
- Brand/catalogue URL: [PASTE BRAND URL]
- Inventory CSV: [UPLOAD CSV WITH name, sku, category, price, stock]
- Database: SQLite for local demo, or a managed SQL database for deployment.

Tasks:
1. Inspect the supplied catalogue URL and extract only publicly visible product name, SKU (if available), category and displayed price. Do not bypass access controls or copy protected content.
2. Ask the operator to review and approve the extracted catalogue before import.
3. Validate the CSV columns and numeric values; report invalid rows rather than silently discarding them.
4. Load approved rows into the inventory database.
5. Configure human roles: Admin, Inventory Manager and Analyst.
6. Expose read-only agent JSON endpoints for catalogue, low stock and inventory summary.
7. Configure an authenticated MCP server exposing only approved tools.
8. Generate a setup report with environment variables, endpoints, test steps and security limitations.

This is a workflow specification for an operator/AI assistant; this sample project does not automatically scrape websites or provision Shopify stores.
