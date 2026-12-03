# Test plan

Use a fresh local database and the Swagger page (http://localhost:5080/swagger/index.html). Screenshots must be captured from real executions; none are included as evidence yet.

| Case | Request | Expected |
| --- | --- | --- |
| TC01 | GET /api/products | 200 |
| TC02 | POST valid product | 201, Location points to GET by id |
| TC03 | GET created id | 200, correct data |
| TC04 | PUT existing id | 204, updated data on GET |
| TC05 | POST duplicate code (also lowercase) | 409 |
| TC06 | POST empty code/name, overlength, price <=0, negative stock | 400 |
| TC07 | PUT duplicate code | 409 |
| TC08 | DELETE existing id | 204 |
| TC09 | GET/PUT/DELETE deleted id | 404 |
| TC10 | Unexpected server exception | 500, safe ProblemDetails, trace ID (design review; controlled fault injection not implemented) |
| TC11 | Search + stock/status filters + sorting | matching rows, both directions |
| TC12 | CSV export | same visible sorted records, formulas neutralized |
| TC13 | Mobile layout | usable controls, table scrolls horizontally |

Automated: `npm test` in frontend; `python tests/api_smoke.py` against a disposable running API. CI runs build, migrations, smoke tests and frontend unit tests. This is not a claim of a successful run until Actions reports success.

For a submission report, add the actual migration/SQLite table screenshot, actual Swagger screenshots for every CRUD operation and validation/404, your own concept/study-case answers, and the repository link. Do not use invented screenshots or claim a test was run when it was not.
