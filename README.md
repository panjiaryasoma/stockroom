# Stockroom

A minimal inventory management workspace for small shops. Manage product records, monitor stock, search/filter/sort, and export the visible inventory to CSV.

## Stack
React + TypeScript + Tailwind CSS, ASP.NET Core (.NET 10), Entity Framework Core, SQLite, Swagger/OpenAPI. Academic backend project name: UTS_IF133_1003240008.

## Run locally
Prerequisites: .NET 10 SDK, Node.js 22 (22.12+), npm, Python 3 (optional API test).

Terminal 1:
```sh
dotnet run --project backend/UTS_IF133_1003240008.csproj
```
The launch profile binds localhost:5080 and enables Swagger at http://localhost:5080/swagger/index.html. The initial EF migration is applied on startup and creates the local SQLite database. Override the database using ConnectionStrings__Inventory if necessary.

Terminal 2:
```sh
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. Vite proxies API calls to port 5080. No mock API: create products with the UI or Swagger.

For a single-process local demo, build the frontend and copy frontend/dist contents into backend/wwwroot before running the backend. Both browser and API then share port 5080.

## Sample SQLite database (optional)

[`database/stockroom-demo.db`](database/stockroom-demo.db) contains 10 fictional products and the applied initial EF migration. The default local database is still created empty by EF Core.

To demo the sample data without modifying the tracked file or your existing inventory, copy it to a new ignored local database and set the connection string. From the repository root in PowerShell:

```powershell
if (Test-Path ./backend/stockroom-demo-local.db) {
    throw "Local demo database already exists; choose a new filename or reuse it without copying."
}
Copy-Item ./database/stockroom-demo.db ./backend/stockroom-demo-local.db
$env:ConnectionStrings__Inventory = "Data Source=$((Resolve-Path ./backend/stockroom-demo-local.db).Path)"
dotnet run --project backend/UTS_IF133_1003240008.csproj
```

Use Terminal 2 as above to run the frontend. To restore the default connection in the same PowerShell session, run `Remove-Item Env:ConnectionStrings__Inventory`.

## Architecture
Browser → HTTP JSON → ProductsController → EF Core DbContext → SQLite. DTO validation, database unique index, and global ProblemDetails handling keep API contracts consistent. Search/filter/sort and dashboard summaries are client-side for the small-inventory scope; CSV exports the filtered/sorted view.

| Method | Endpoint | Status |
|---|---|---|
| GET | /api/products | 200 |
| GET | /api/products/{id} | 200 / 404 |
| POST | /api/products | 201 / 400 / 409 |
| PUT | /api/products/{id} | 204 / 400 / 404 / 409 |
| DELETE | /api/products/{id} | 204 / 404 |

Example:
```json
{"code":"PRD-001","name":"Keyboard Mechanical","price":750000,"stock":12,"isActive":true}
```

Codes are trimmed and normalized to uppercase; names are trimmed; price must be positive, stock a nonnegative integer. A database unique index rejects duplicates even on concurrent requests. Unexpected exceptions return a generic 500 with trace ID; internal details are not sent to clients.

Stock bands: 0 = empty, 1–4 = low, 5+ = available. Active status is independent. Inventory value uses listed price × units, including inactive products; not accounting valuation or profit.

## Tests
- Frontend: `cd frontend && npm test && npm run build`.
- API: `python tests/api_smoke.py` from repo root against a **disposable** local database.
- CI: [GitHub Actions](https://github.com/panjiaryasoma/stockroom/actions).
- Manual evidence checklist: [docs/testing.md](docs/testing.md).

## Boundaries
Local, single-user portfolio/learning prototype, not a production inventory system. No authentication, authorization, audit history, purchase/stock movements, multi-user concurrency protection, or production hosting. Do not expose the API publicly without those safeguards. Runtime SQLite files, secrets and generated builds are ignored; only the fictional sample database is tracked. The frontend currently installs pinned direct dependencies via npm install; generate and commit a package lock in a connected build environment before adopting npm ci. Test screenshots and the student report must be prepared from actual runs.
