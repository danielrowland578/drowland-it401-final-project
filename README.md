# IT401 Project Template

```
READEME Documentation:
ThreatPulse
Daniel Rowland
IT401 - Web Intelligence Assignment A1

The Purpose of this Application is to server the Cyber Security Analysts by simplifying the threats they need to assess in one app. This addresses the problem of too much information when doing a cyber security job and simplyfying everything into one app.

I plan to make this a full app that pulls data in a simulated enviroment and simplifies that data. I hope to be able to pull simulated data and make it easier to read the information, as well as the assets page. Currently, we have a main page that shows the information, a intellegence page, where you can view JSON pulled data, and an about page, about ThreatPulse

This will eventually manage plenty of assets, information on intelligence from JSON pulled data, and other threat viewing such as critical alerts and active threats

Some major directories and files include: 
Flask entry point and configuration
Routes and services directories
JSON threat data store (intelligence.html)
Shared and page-specific templates
CSS styling (style.css)
Tests and dependencies (app.py, test_app.py)
Current Threat Pulse application purpose

![alt text](image.png)
![alt text](image-1.png)
![alt text](image-2.png)
![alt text](image-3.png)
![alt text](image-4.png)

I plan to include multiple assets and include web pages for critical alerts and active threats, and many more.

~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

ThreatPulse
Daniel Rowland
IT401 - Web Intelligence Assignment A2

(put readme information here)

## External Information Sources

### API service used

Threat Pulse uses the APIFreaks API for live domain infrastructure and WHOIS-style lookups.

### API endpoint(s)

The application sends requests to the APIFreaks domain lookup endpoint configured in `services/domain_lookup_service.py`. The endpoint receives a user-provided domain and returns infrastructure metadata such as registration, nameserver, DNS, and hosting-related information when available.

### Website(s) scraped

The application scrapes Bing HTML search results at `https://www.bing.com/search` for public threat-intelligence context. Search results are filtered for relevance before they are displayed.

### Purpose of each source

- APIFreaks provides live domain infrastructure intelligence for the domain lookup workflow.
- Bing provides public web context, source links, and summaries that supplement the local threat records.
- The local JSON store provides the primary set of Threat Pulse records used by the intelligence dashboard.

## Application Workflow

1. A user opens the dashboard or intelligence page.
2. `SearchService` loads threat records from `data/threats.json` and applies search, severity, status, and source filters.
3. `WebScraperService` searches Bing for each matching threat, extracts relevant HTML results, cleans the text, and calculates a risk score.
4. The Flask route combines local threat data with available external context and renders the result with Jinja templates.
5. For domain infrastructure lookup, the submitted domain is validated and sent to APIFreaks. The normalized response is rendered in the lookup page.

## Information Model

### Local information

Local threat records include:

- `id`
- `title`
- `severity`
- `category`
- `source`
- `status`
- `first_seen`
- `description`
- `indicators`

These records are stored in `data/threats.json` and form the primary intelligence feed.

### Externally acquired information

Scraped threat records may be enriched with:

- `web_summary`
- `web_reference`
- `reference_title`
- `web_risk_score`
- `web_risk_label`

Domain lookup responses are acquired from APIFreaks and contain normalized domain, registrar, nameserver, DNS, and infrastructure fields returned by that service. External fields are supplemental and do not replace the local threat record.

## Environment Variables

Create a `.env` file in the project root. Do not commit actual secrets.

```env
SECRET_KEY=replace-with-a-development-secret
APIFREAKS_API_KEY=replace-with-your-apifreaks-key
FLASK_ENV=development
```

The application supports `API_KEY` as a compatibility fallback, but `APIFREAKS_API_KEY` should be used for domain lookups.

## Installation Instructions

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. Install the required dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Create `.env` in the project root and add the environment variables listed above.

4. Start the application:

   ```bash
   python app.py
   ```

5. Open [http://127.0.0.1:5000](http://127.0.0.1:5000).

Required dependencies include Flask, Requests, python-dotenv, and pytest for testing.

## Current Features

- APIFreaks API integration for live domain infrastructure lookup.
- Bing HTML web scraping for public threat-intelligence context.
- HTML decoding, tag removal, whitespace normalization, and result relevance filtering.
- Risk scoring based on local severity, indicators, and terms found in external context.
- User search and filtering by text, severity, status, and source.
- Concurrent scraper requests with preserved threat ordering.
- Error handling for missing credentials, failed requests, invalid inputs, and incomplete search results.

## Error Handling

- **Missing API key:** The domain lookup page displays a configuration message when `APIFREAKS_API_KEY` is not set.
- **API errors:** Request failures and invalid API responses are caught and displayed as user-facing lookup errors rather than crashing the application.
- **Invalid user input:** Domain validation rejects malformed or unsupported domain values before a lookup is attempted.
- **Missing HTML elements:** The scraper returns no enrichment when Bing results do not contain the expected result link or snippet. The local threat record remains available.
- **Unrelated search results:** Results without meaningful overlap with the threat title, category, or indicators are discarded.

## Ethical Considerations

- External results retain a source title and link for attribution.
- Requests use a short timeout and bounded concurrency to reduce load on the search provider.
- The scraper only reads publicly available search-result HTML and does not bypass access controls.
- API usage should follow APIFreaks terms, quotas, and rate limits.
- Scraped information should be treated as supporting intelligence and independently verified before taking action.

## Known Limitations

- Threat records are currently stored in a local JSON file rather than a persistent database.
- Bing HTML structure may change, which can require parser maintenance.
- Search availability and result quality depend on network access, provider responses, and query relevance.
- External context is not cached, so page loads may perform new searches.
- Risk scores are heuristic indicators and are not a substitute for analyst judgment.
- APIFreaks results depend on API availability, account limits, and the data returned for a domain.

## Future Work

The next development phase will replace the local JSON store with persistent storage. A database will store threat records, domain lookup results, scraped source metadata, risk scores, timestamps, and analyst review status. Future work will also include scheduled refresh jobs, deduplication, historical score tracking, user accounts, audit logging, and configurable retention policies. This will allow Threat Pulse to preserve intelligence between restarts, compare changes over time, and support multiple analysts working with the same data.

API Screenshots
![alt text](image-5.png)
![alt text](image-6.png)
![alt text](image-7.png)
![alt text](image-8.png)
![alt text](image-9.png)

Web Scraping Images:
![alt text](image-12.png)

~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

ThreatPulse
Daniel Rowland
IT401 - Web Intelligence Assignment A3

## Project Overview

Threat Pulse is a Flask cybersecurity intelligence application for security analysts. It combines a dashboard, threat records, public web context, domain lookups, and an asset inventory in one workspace.

## Information Persistence

- Asset records are stored in the Aiven MySQL `assets` table so inventory changes persist between requests and application restarts.
- Threat records are stored locally in `data/threats.json`.
- APIFreaks lookup responses and Bing search enrichment are fetched for a request and are not persisted.
- Search terms and filters are request parameters and are not persisted.

## Database Schema

The app uses `mysql-connector-python` directly; it does not use SQLAlchemy. `AssetService` creates the `assets` table with `CREATE TABLE IF NOT EXISTS` when the Assets page first connects. The MySQL user needs table-creation and CRUD permissions.

| Column | Type | Description |
| --- | --- | --- |
| `id` | `BIGINT UNSIGNED` | Auto-incrementing primary key. |
| `name` | `VARCHAR(120)` | Required asset name. |
| `asset_type` | `VARCHAR(40)` | Server, Database, Endpoint, Network, or Storage. |
| `owner` | `VARCHAR(120)` | Optional owner or team. |
| `environment` | `VARCHAR(80)` | Required environment. |
| `address` | `VARCHAR(255)` | Optional network address. |
| `status` | `VARCHAR(32)` | Active, Maintenance, or Offline; defaults to Active. |
| `risk` | `VARCHAR(32)` | Critical, High, Medium, or Low; defaults to Low. |
| `created_at` | `TIMESTAMP` | Row creation time. |
| `updated_at` | `TIMESTAMP` | Creation and last-update time. |

Indexes support searches by name and asset type. Asset names are not unique, so duplicate names are currently allowed; the row ID is the unique key.

## Application Architecture

The browser sends requests to Flask routes in `routes/main.py`. Those routes render Jinja templates or call services: `AssetService` talks to Aiven MySQL, `SearchService` reads the JSON threat feed, `WebScraperService` retrieves temporary Bing context, and `DomainLookupService` calls APIFreaks. `config.py` loads settings from environment variables, and `static/style.css` styles the pages. MySQL access uses the Connector/Python driver, not an ORM.

## Information Flow

1. A user opens the dashboard, Assets, intelligence, or domain lookup page.
2. The Assets route passes search and filter criteria to `AssetService`, which ensures the table exists and reads matching MySQL rows.
3. Create and update forms are validated server-side, then written with parameterized SQL. Delete actions use the asset's ID. Changes are committed and the page displays a result message.
4. The intelligence route filters local JSON threat records and adds any available public web context to the response without changing the JSON file.
5. The domain lookup route sends the submitted domain to APIFreaks and renders the returned details without saving them.

## Current Features

- Dashboard with threat summaries and recent incidents.
- APIFreaks domain infrastructure and WHOIS-style lookup.
- Bing HTML search for supplemental threat context and heuristic risk scoring.
- MySQL-backed asset inventory with create, read, update, and delete operations.
- Asset search by name, owner, environment, or address, with type and status filters.
- Threat search and filtering by text, severity, status, and source.
- Asset input validation and parameterized database queries.

## Project Structure

- `app.py`, `config.py`: Flask application factory and environment-based configuration.
- `routes/main.py`: Web routes and request handling.
- `services/`: MySQL asset CRUD, threat search, APIFreaks, scraping, and supporting integrations.
- `data/threats.json`: Local persistent threat records.
- `templates/`, `static/`: Jinja pages and shared CSS.
- `models/`: Model package.
- `tests/test_app.py`: Application and service tests.
- `requirements.txt`: Python dependencies.
- `.env.example`: Environment-variable template; keep real values in the ignored local `.env` file.

## Installation Instructions

1. Clone the course repository. **[Add the repository URL here; it is not available in this workspace.]**

   ```bash
   git clone <YOUR_REPOSITORY_URL>
   cd drowland-it401-final-project
   ```

2. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   On macOS or Linux, use `source .venv/bin/activate`.

3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Create `.env` in the project root and set the variables listed below. Do not commit the file or include credentials in this README.
5. Ensure the Aiven database named by `MYSQL_DATABASE` exists and the configured user can create tables and perform CRUD operations. No manual table creation or seed data is required; the app creates an empty `assets` table on the first Assets request.
6. Run `python app.py`, then open [http://127.0.0.1:5000](http://127.0.0.1:5000). The Assets page is at `/assets`.

Run tests with `python -m pytest -q`.

## Environment Variables

Do not enter actual secrets in this README.

| Variable | Required | Purpose |
| --- | --- | --- |
| `MYSQL_HOST` | Yes for Assets | Aiven MySQL hostname. |
| `MYSQL_PORT` | No | MySQL port; defaults to `3306`. |
| `MYSQL_DATABASE` | Yes for Assets | Database name inside the Aiven service. |
| `MYSQL_USER` | Yes for Assets | Aiven database username. |
| `MYSQL_PASSWORD` | Yes for Assets | Aiven database password. |
| `MYSQL_SSL_CA` | No | Optional local path to a CA certificate; when set, certificate and host identity checks are enabled. |
| `APIFREAKS_API_KEY` | For domain lookup | APIFreaks API key; `API_KEY` is supported as a fallback. |
| `SECRET_KEY` | Recommended | Flask session signing key. |
| `FLASK_ENV` | No | `development` or `production`; defaults to development configuration. |
| `AI_SERVICE_API_KEY` | No | Optional AI-service setting; not required by current page workflows. |

## Error Handling

- Missing MySQL settings or connection failures are shown as user-facing messages; detailed database exceptions are logged server-side.
- Invalid asset fields are rejected and reported through form feedback. Missing asset IDs produce a not-found message.
- A missing APIFreaks key or failed API request is reported on the domain lookup page.
- Bing network failures or irrelevant search results produce no enrichment; local threat records remain available.

## Screenshots

The README includes screenshots of the homepage, the Aiven service view, and Assets-page CRUD states, including example rows shown in an earlier interface capture. The live asset table is empty after the CRUD test.

## Design Decisions

- Assets are persisted because inventory should survive application requests and restarts; threats remain in JSON for the current scope.
- A single `assets` table is sufficient for the current inventory workflow. Optional owner and address fields are nullable, while type, status, and risk values are validated by the application.
- `AssetService` isolates database work from route handlers. SQL parameters are bound separately from query text.
- Duplicate names are allowed; the auto-incrementing ID uniquely identifies each asset. No deduplication policy is implemented.

## Known Limitations

- Only assets use MySQL. Threats remain in a local JSON file; domain and scraped lookup results are temporary.
- Asset names may be duplicated. The inventory has no pagination or bulk editing.
- The app has no user authentication, authorization, or audit log and is not ready to be exposed as a production service.


## Future Work: A4 Search & Information Retrieval

 Proposed work is to expand search across asset and threat information, add sorting and pagination for larger result sets, and evaluate MySQL full-text search if it matches the assignment requirements. Search and filter behavior should be covered by tests for combined filters, empty results, and database errors.

mySQL Screenshots on the Assets.html page. CRUD demonstrated
![alt text](image-13.png)
![alt text](image-14.png)
![alt text](image-15.png)
![alt text](image-16.png)
![alt text](image-17.png)
![alt text](image-18.png)
![alt text](image-19.png)
![alt text](image-20.png)
![alt text](image-21.png)
![alt text](image-22.png)

~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

ThreatPulse
Daniel Rowland
IT401 - Web Intelligence Assignment A4

## Project Overview

ThreatPulse is a Flask web application that combines a searchable asset inventory, local threat intelligence, live domain lookups, and public web context. It helps cybersecurity analysts and IT administrators locate systems, review their recorded status and risk, and investigate threats from one workspace.

A4 expands the Assets page with keyword search, combined filters, clickable sorting, and database pagination. These features help users find specific systems without scanning the entire inventory. The Intelligence page separately searches local threat records; asset and threat searches are not combined.

This section describes the current A4 implementation. Earlier assignment sections describe earlier versions, including limitations that A4 has since addressed.

## Search and Retrieval Features

| Feature | Current behavior |
| --- | --- |
| Keyword search | Case-insensitive substring matching. Every whitespace-separated asset keyword must match at least one searchable field. |
| Fields searched | Asset name, type, owner, environment, network address, status, and risk. |
| Filters | Name, owner, address, and environment substring filters; type, status, and risk exact-value filters. All supplied filters are combined. |
| Sorting | Click Asset, Type, Owner, Environment, Network address, Status, or Risk for alphabetical sorting. Updated sorts by timestamp. Clicking the selected heading reverses direction. |
| Ranking method | No relevance score or relevance ranking is implemented for assets. Results use the selected column order, with ascending ID as a tie-breaker. |
| Pagination | Ten matching assets per page, with Previous/Next controls and a page count. Sorting and filters persist between pages. |
| Retrieval feedback | The page shows the displayed range and matching total, a no-results message, and a Clear link when filters are active. Summary cards describe the full inventory. |
| Search telemetry | Not implemented. Search-history storage, query analytics, click tracking, and relevance ratings are outstanding. |

## Search Workflow

```text
User enters keywords and/or filters on /assets
    -> Browser submits a GET request with search parameters
    -> Route trims filter values and checks sort/page parameters
    -> AssetService builds parameterized MySQL WHERE conditions
    -> MySQL counts all matching records
    -> Requested page is clamped to the available page range
    -> MySQL applies ORDER BY, LIMIT 10, and OFFSET
    -> Flask renders rows, matching count, sort arrows, and page controls
```

Changing a filter or sort starts at the first page. Page links preserve the active query, filters, sort column, and direction. Retrieval does not currently write a search-history record.

## Searchable Information

| Record/source | Searchable fields | Filters | Ranking |
| --- | --- | --- | --- |
| Assets: MySQL `assets` table | `name`, `asset_type`, `owner`, `environment`, `address`, `status`, `risk` | Name, owner, address, environment, type, status, risk | No relevance weighting; selected column sort and ID tie-breaker. |
| Threats: `data/threats.json` | `title`, `category`, `source`, `description` | Severity, status, source | Original JSON feed order is preserved. |

Asset fields cover the identifiers, ownership, location, and operational details analysts use to find systems. Specific text filters narrow searches to one field; categorical filters provide predictable choices. Asset IDs and timestamps are not keyword-search fields, although Updated is sortable. Missing owners display as Unassigned, but that display label is not stored as searchable owner text.

The `models/` directory currently contains only a package initializer. Assets are retrieved through `AssetService`, and threats through `SearchService`; there are no ORM model classes or unified search index. No asset field has an assigned relevance weight.

## Retrieval Strategy

Asset keyword matching uses MySQL `LOWER(COALESCE(column, '')) LIKE %s ESCAPE '!'`. Each keyword becomes a `%keyword%` substring pattern. Fields within one keyword condition are joined with OR; separate keyword conditions and all supplied filters are joined with AND. For example, `server production security` can match type, environment, and owner on the same asset.

Name, owner, address, and environment filters use the same substring strategy. Type, status, and risk use case-insensitive equality. SQL wildcard characters `%` and `_`, and the escape character `!`, are escaped so search input is treated literally. Values are bound separately from SQL text. Sort columns and directions are selected from allowed values before being placed in `ORDER BY`.

The default asset order is name A–Z, followed by ascending ID for ties. Text sorting is case-insensitive; missing owners sort using the displayed Unassigned label. Updated sorts chronologically. Risk sorts alphabetically rather than by severity, and network addresses sort as text rather than numerically by IP octet. Sorting occurs before pagination across the full matching result set.

Assets use `LIKE`, not `ILIKE`, MySQL full-text search, or semantic search. Threat search uses a case-insensitive Python substring check against concatenated fields; its complete query is matched as one string rather than split into independent keywords.

The scraper separately selects a Bing result using overlapping terms from the threat title, category, and indicators. Its heuristic risk score enriches threat cards but does not rank asset results or reorder the threat feed. Current retrieval lacks synonym expansion, stemming, and relevance weighting. Leading-wildcard substring searches may become expensive as the inventory grows.

## Search Telemetry

**Not implemented:** the application does not persist structured search events, result counts, durations, selected-result clicks, or user feedback. Search values appear in GET URLs, and development server access logs may contain those URLs; these logs are not a dedicated telemetry system.

A future implementation could record query text, filters, sort choice, result count, execution time, and timestamp. Aggregate analysis could identify common searches, zero-result queries, and slow retrieval paths, informing query suggestions, indexing, and later recommendations. Retention and handling of potentially sensitive search text would need to be defined before collection begins.

## Database Schema

The current application schema contains one table used by Assets. A4 adds retrieval behavior without adding tables or columns.

| Table | Purpose | Primary key | Relationships |
| --- | --- | --- | --- |
| `assets` | Persistent inventory for CRUD, search, filters, sorting, and pagination | `id`: auto-incrementing unsigned BIGINT | No foreign keys or relationships to other application tables. Threats remain in JSON. |

| Attribute | Definition/purpose |
| --- | --- |
| `name` | Required VARCHAR(120), searchable asset name. |
| `asset_type` | Required VARCHAR(40), searchable/filterable type; returned to templates as `type`. |
| `owner` | Nullable VARCHAR(120), responsible person/team. |
| `environment` | Required VARCHAR(80), deployment environment. |
| `address` | Nullable VARCHAR(255), network address or hostname. |
| `status` | Required VARCHAR(32), defaults to Active. |
| `risk` | Required VARCHAR(32), defaults to Low. |
| `created_at` | Timestamp populated when inserted. |
| `updated_at` | Timestamp updated automatically when the record changes. |

The table uses InnoDB and utf8mb4, with ordinary indexes on `name` and `asset_type`. It has no full-text index. `AssetService` runs `CREATE TABLE IF NOT EXISTS` when opening a database operation. This creates a missing table but does not migrate an incompatible existing schema.

**Search-history/telemetry schema: outstanding.** No such table, primary key, attributes, or relationships are implemented, so an implemented telemetry schema cannot be documented yet.

## Current Features Through A4

- Homepage and shared navigation for the ThreatPulse workspace.
- APIFreaks live domain WHOIS API integration, returning registrar, registration, expiry, and nameserver information.
- Bing HTML scraping with text cleanup, source attribution, relevance filtering, and heuristic threat-risk scoring.
- Local JSON threat keyword search with severity, status, and source filters.
- Aiven MySQL persistence for asset inventory and create, read, update, and delete operations using bound SQL parameters.
- Asset keyword search across seven fields, combined basic/advanced filters, and a Clear action.
- Clickable column sorting with ascending/descending indicators and ten-row pagination.
- Matching-result counts, displayed ranges, and no-results feedback.
- Asset data validation for required fields, length limits, and allowed type/status/risk values. Optional owner/address fields can be omitted; network-address syntax is not validated.
- A demo-data script that adds 30 clearly fictional assets with `demo-` names and documentation-range addresses. Each invocation adds another batch and preserves existing rows.
- Automated search, filtering, sorting, pagination, validation, and route tests.

Asset relevance ranking and structured search telemetry remain unimplemented. The scraper's risk scoring is separate from asset retrieval ranking.

## Project Structure

```text
drowland-it401-final-project/
|-- app.py                         # Flask app factory and development entry point
|-- config.py                      # Environment-based configuration
|-- requirements.txt               # Python dependencies
|-- .env.example                   # Environment template; no real credentials
|-- README.md                      # Setup and assignment documentation
|-- routes/
|   |-- __init__.py
|   `-- main.py                    # Pages, search parameters, CRUD handlers
|-- services/
|   |-- __init__.py
|   |-- asset_service.py           # MySQL schema, validation, CRUD, retrieval
|   |-- search_service.py          # Local JSON threat search
|   |-- domain_lookup_service.py   # APIFreaks integration
|   |-- web_scraper_service.py     # Bing parsing, relevance and risk scoring
|   |-- api_service.py             # Generic HTTP client helper
|   `-- ai_service.py              # AI integration scaffold
|-- models/
|   `-- __init__.py                # Model package placeholder
|-- data/
|   `-- threats.json               # Local threat records
|-- templates/
|   |-- base.html                  # Shared layout
|   |-- index.html                 # Homepage
|   |-- assets.html                # Inventory forms, search, table, page controls
|   |-- intelligence.html          # Threat intelligence results
|   |-- domain_lookup.html         # Domain lookup workflow
|   `-- about.html                 # Application background
|-- static/
|   `-- style.css                  # Shared and page-specific styling
|-- scripts/
|   `-- seed_demo_assets.py        # Optional fictional inventory generator
`-- tests/
    |-- __init__.py
    |-- test_app.py                # Route, filter, link, and integration-unit tests
    `-- test_asset_search.py       # SQL retrieval, sorting, and pagination tests
```

Screenshot PNG files are stored in the project root. There is currently no migrations directory or telemetry module.

## Installation Instructions

1. Clone the repository and enter the project directory:

   ```powershell
   git clone https://github.com/danielrowland578/drowland-it401-final-project.git
   cd drowland-it401-final-project
   ```

2. Create a virtual environment and install dependencies:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. Create a local `.env` using the variable names in the next section. Copy connection values from the existing Aiven MySQL service. Do not commit credentials. If using `.env.example`, put `MYSQL_SSL_CA=` on its own line and remove the accidentally attached comment from its value.

4. Ensure the configured database exists and the account can connect, create the `assets` table, and perform CRUD. No migration command exists in this repository. The first asset database operation creates the table if missing; changes to an existing table require a separate schema update.

5. Start the application:

   ```powershell
   .\.venv\Scripts\python.exe app.py
   ```

   Open [http://127.0.0.1:5000](http://127.0.0.1:5000) or go directly to `/assets`. The process must have network access to the Aiven host and configured port. During local verification, sandboxed execution caused Windows error 10013; running with the necessary network permission restored database access.

6. Optionally add a new batch of 30 fictional assets:

   ```powershell
   .\.venv\Scripts\python.exe scripts/seed_demo_assets.py
   ```

7. Run the test suite:

   ```powershell
   .\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
   ```

## Environment Variables

Use the names read by `config.py`; generic `DB_*` and `RAPIDAPI_KEY` names are not used by this application.

| Variable | Requirement and purpose |
| --- | --- |
| `MYSQL_HOST` | Required for Assets: Aiven MySQL hostname. |
| `MYSQL_PORT` | MySQL port from the service connection settings; defaults to 3306. |
| `MYSQL_DATABASE` | Required for Assets: existing database name. |
| `MYSQL_USER` | Required for Assets: database username. |
| `MYSQL_PASSWORD` | Required for Assets: database password. |
| `MYSQL_SSL_CA` | Optional local certificate path; enables certificate and hostname verification when provided. Leave empty if not configured. |
| `APIFREAKS_API_KEY` | Required for live domain lookup. |
| `API_KEY` | Compatibility fallback for the domain API key. |
| `SECRET_KEY` | Flask session signing key; replace the development default. |
| `FLASK_ENV` | Configuration selector: development or production. |
| `AI_SERVICE_API_KEY` | Optional scaffold setting; not required for current search workflows. |

No actual credentials are included here.

## Error Handling

| Situation | Current behavior |
| --- | --- |
| Empty query | Applies any selected filters; with no filters, shows the full inventory in pages. Whitespace is trimmed. |
| Invalid filters | UI dropdowns offer known options. Manually supplied nonmatching values generally return no results; search filter values are not rejected with a validation message. CRUD forms separately validate allowed values. |
| Invalid page numbers | Nonnumeric pages default to 1; zero/negative pages become 1; pages beyond the last page become the last available page. Empty results use page 1 of 1. |
| Invalid sort | Unknown columns fall back to Asset; direction defaults to ascending unless the value is `desc`. |
| No results | Shows “No assets match these filters,” a zero result count, and Clear. |
| Database errors | Missing settings show a configuration notice. Connection/query failures show a database error notice and log the exception server-side. CRUD failures show flash messages. |
| Telemetry failures | Not applicable yet: there is no telemetry write or telemetry failure-handling path. |

## Search Evaluation

Five representative automated queries use the fixed four-record fixture in `tests/test_asset_search.py`. These are repeatable test-fixture results, not counts from the changing online inventory. The fixture contains `prod-api-01`, `prod-db-01`, `test_100%!-node`, and `testX100abc-node`.

| Query and filters | Expected results | Actual results |
| --- | --- | --- |
| `SERVER production SECURITY` | `prod-api-01`, matching across type, environment, and owner | `prod-api-01`; passed. |
| `critical` | `prod-db-01`, matching its risk | `prod-db-01`; passed. |
| `10.0.0` | `prod-api-01`, matching its network address | `prod-api-01`; passed. |
| `production`, type Database, status Maintenance, risk Critical | `prod-db-01`, satisfying every condition | `prod-db-01`; passed. |
| `production`, owner Network | No results, because no fixture record satisfies both | No results; passed. |

For the four nonempty cases, precision and recall are each 1.0 against these explicitly defined fixture expectations. The empty case confirms rejection of incompatible conditions; precision is undefined when no records are returned. These small checks do not establish precision or recall on realistic analyst searches or a larger labeled dataset. A broader human-labeled evaluation remains outstanding.

Ranking quality cannot be evaluated as relevance ranking because assets have no relevance score. Sorting tests check each selectable column in both directions, deterministic ties, and order across page boundaries. SQL retrieval tests use a SQLite adapter that substitutes parameter placeholders; they do not fully reproduce MySQL collation or TLS/network behavior. Separate live MySQL checks confirmed 36 assets across four pages and owner/type sorting across page boundaries at the time of A4 verification. Inventory counts can change with CRUD.

The current suite contains 46 passing tests. Planned evaluation improvements include labeled analyst queries, synonym and punctuation cases, larger datasets, retrieval timing, and a comparison with full-text or semantic retrieval.

## Screenshots

The screenshots below cover the search form, keyword results, combined filters, pagination, and sortable headings/results. Search/filter captures show the earlier six-asset inventory; pagination and sorting captures include the fictional demo assets.

Search form, keyword search, and filtered results:

![Keyword search for DB-1](image-23.png)
![Keyword search for laptop](image-24.png)
![Assets filtered to active servers](image-25.png)
![Assets filtered to offline status](image-26.png)
![Expanded advanced asset filters and retrieval count](image-32.png)

Pagination:

![Asset pagination on page 1 of 4](image-27.png)
![Asset pagination on page 2 of 4](image-28.png)

Sorted results:

![Assets sorted by name ascending](image-29.png)
![Assets sorted by type descending](image-30.png)
![Assets sorted by network address ascending](image-31.png)

## Design Decisions

- Searchable fields reflect how analysts identify systems: names, types, people/teams, environments, addresses, status, and risk. Dates and numeric IDs are excluded from keyword matching to keep the search focused on descriptive information.
- Separate field filters distinguish similarly named systems and combine with keywords. Exact type/status/risk values support predictable category selection; text fields allow partial matches.
- Every keyword must match somewhere on the same record, preventing results that satisfy only one word. No relevance weights are assigned; users choose a transparent column sort, with ID ensuring consistent ties.
- Ten assets per page keep the table manageable. Counting and slicing in MySQL avoids loading every matching row into Python. Pagination preserves the current retrieval context.
- Visible counts and empty-result messages provide immediate retrieval feedback. Planned telemetry would support later intelligence by identifying common intent, failed searches, and performance bottlenecks; that collection is not yet implemented.

## Known Limitations

- Substring matching does not understand synonyms, semantic intent, stemming, or singular/plural equivalence. Some forms match incidentally because one contains the other.
- There is no asset relevance ranking, personalized search, or unified asset/threat retrieval.
- Leading-wildcard `LIKE` with lowercase expressions can limit ordinary index use as the inventory grows; no full-text index exists.
- Sorting risk alphabetically does not prioritize severity; network addresses use text order.
- Offset pagination may become slower at large offsets. Concurrent inventory changes can shift results between requests.
- Query analytics, search-history tables, click tracking, and dedicated telemetry failure handling are absent.
- A no-results screenshot and a larger labeled search evaluation are still outstanding.
- Only assets persist in MySQL. Threats remain in JSON, and external enrichment is temporary and depends on provider/network availability.
- Asset names can be duplicated. Authentication, authorization, and an application audit log are not implemented.

## Future Work: A5 and Later

Potential next steps are structured search telemetry with retention controls and nonblocking failure handling, a labeled retrieval benchmark, query suggestions/autocomplete, and evaluation of MySQL full-text search. Later work could explore semantic search with embeddings, personalized ranking, recommendations, and retrieval-augmented generation. These are proposed enhancements, not current capabilities.

## Decision Support System (DSS)

Open [Decision Support](http://127.0.0.1:5000/decisions) from the dashboard,
Assets sidebar, or AI assistant. It uses the same local Ollama setup described
below; no additional packages, API keys, or MySQL connection are needed.

### Analyst workflow

1. Select a bundled threat, optionally describe a decision objective, and set
   exposure reduction, response speed, and service continuity weights (1–5).
2. Generate a comparison of **Investigate and verify**, **Propose targeted
   containment**, and **Monitor and reassess**. Local AI supplies a summary,
   rationale, proposed steps, evidence field pointers, and uncertainty.
3. Inspect the side-by-side table, tradeoffs, scoring assumptions, and saved
   source evidence. Only the selected record is supplied, not live asset data.
4. Choose a strategy, defer for more evidence, or reject all alternatives.
   Record a reason, usefulness rating, main concern, and observed outcome if
   available. Saving a decision does not execute a security action.
5. Revisit a saved comparison to append a review or update an outcome. Generate
   another comparison to explore different weights or incorporate feedback.

### Explainability and uncertainty

Scores are explicit **policy assumptions**, separate from AI-generated prose.
Each criterion uses an ordinal 1–5 score; higher means more favorable. The
weighted policy score is `sum(score * weight) / sum(weights)`. Baselines in
`services/decision_service.py` are:

| Alternative | Exposure reduction | Response speed | Service continuity |
| --- | --- | --- | --- |
| Investigate and verify | 3 | 3 | 4 |
| Propose targeted containment | 5 | 4 | 1 |
| Monitor and reassess | 1 | 2 | 5 |

For Contained/Resolved records, containment's exposure reduction becomes 1 and
monitoring's becomes 3. An ongoing incident has not been established in those
cases. Severity does not alter these generic strategy assumptions. Objectives
inform AI prose; only weights and status influence scores. Tied highest scores
are labeled; alphabetical strategy ID ordering carries no preference. Scores
are not measured efficacy, risk probabilities, or model confidence.

Every comparison explicitly labels evidence confidence **limited / uncalibrated**.
The input is one static demo record without corroboration, current timestamps,
asset impact, or live telemetry. Relative `first_seen` labels are static text.
Evidence drawers show exact values from a saved snapshot and identify the local
source as `data/threats.json`. AI-selected field pointers show what was referenced;
they do not verify an inference. Source labels are not independently authenticated.

### Feedback, persistence, and trustworthy AI

`services/decision_store.py` stores comparison snapshots and append-only reviews
in local SQLite at `instance/decisions.sqlite3` (ignored by Git). The `comparisons`
table stores ID, UTC creation time, threat ID, and the JSON snapshot, including
model, policy version, input record, objective, weights, scores, generated text,
and prior feedback. The `reviews` table stores comparison ID, UTC time, choice,
reason, usefulness, concern, and outcome. Reviews never overwrite the original
comparison. This storage is independent of Aiven asset CRUD.

The latest three reviews for the same threat are passed as **unverified context**
to future generations so the assistant can address corrections or missing
evidence. The exact supplied feedback remains visible in the new snapshot.
This is an interaction feedback loop, not model retraining or demonstrated
improvement. Successful weights are remembered in the browser session; choosing
new weights resets those preferences. Prior feedback never silently changes
scores or historical recommendations.

Structured model output must contain all three distinct strategy IDs, bounded
text and step lists, valid nonempty evidence fields, and no references to other
threat IDs. Invalid output is rejected without saving a recommendation. These
checks cannot detect every unsupported claim or unsafe suggestion. Model text
is HTML-escaped. DSS POST forms use session CSRF tokens and server-side input
validation. The existing AI transport stays on loopback with proxy inheritance
and redirects disabled. No recommendation can run commands or change assets.

All app users share this local workspace, with no authentication or user-level
access controls. Objectives and feedback persist and should not contain secrets
or personal information. Local inference alone does not establish privacy on a
shared computer or make this suitable for public deployment.

### Usefulness evaluation

The evaluation panel reports saved/reviewed comparison counts, mean reported
usefulness, agreement with any highest-scoring strategy, concerns, and observed
outcome counts. Only the latest review per comparison contributes, preventing
repeated reviews from inflating the sample. Agreement includes deferrals and
rejections in its denominator; all tied highest options count as agreement.
Empty samples show no rating, rather than an invented success rate.

These are voluntary self-reports subject to selection bias, not accuracy,
safety, or causal effectiveness measures. Outcomes are not independently
verified. To evaluate with analysts, compare multiple weight settings, inspect
the source record, record usefulness and concerns, then regenerate with those
concerns and judge whether the new advice addresses them. Include contained or
resolved threats, missing context, rejected advice, and service outages. Do not
interpret a higher acceptance rate as proof of better recommendations.

Automated DSS checks cover priority sensitivity, inactive-status scoring,
structured output rejection, evidence field validation, persistence, escaping,
CSRF/input validation, latest-review evaluation, feedback reuse, and model
failure handling. Run the complete suite with:

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

Human usefulness evaluation remains to be collected; automated behavior checks
do not establish recommendation quality.

## Local AI question answering

Open [Ask Threat Pulse](http://127.0.0.1:5000/ask) to ask cybersecurity questions or
questions about the bundled `data/threats.json` records. This feature uses a local
Ollama model and does not require Aiven, a provider account, or an API key.
The dashboard and Assets navigation include a link to the assistant.

Windows setup (from the project folder, after installing `requirements.txt`):

```powershell
# Download and checksum-verify the official portable Ollama runtime.
.\.venv\Scripts\python.exe scripts/setup_local_ai.py

# Start the local service in the background, with cloud features disabled.
.\scripts\start_local_ai.ps1

# One-time model download (approximately 1.4 GB).
.\.local-ai\runtime\ollama.exe pull qwen3:1.7b

# Start Flask, then open http://127.0.0.1:5000/ask.
.\.venv\Scripts\python.exe app.py
```

If PowerShell blocks the helper under its execution policy, run
`powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start_local_ai.ps1`.
This applies only to that script process; it does not change the machine policy.
On later launches, only the start helper and Flask are needed. The helper starts
Ollama with `OLLAMA_MODELS` pointing at this project's `.local-ai/models` folder;
the model-download command connects to that running service. Runtime files,
models, and service logs under `.local-ai/` are excluded from Git. The runtime
download is about 1.6 GB and needs several GB when extracted. Setup requires
internet access; subsequent question answering uses the downloaded local model.

Optional `.env` settings (these defaults already work):

```env
OLLAMA_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen3:1.7b
```

The assistant sends each question and the bundled threat records to Ollama's
loopback HTTP API. It rejects remote API URLs and cloud model names, disables
HTTP proxy inheritance, and does not follow redirects. The start helper sets
`OLLAMA_NO_CLOUD=1` for its service process. No question history is saved by the
application. If an Ollama service is already running, the helper reuses it;
configure that service's storage and cloud settings separately.

Answers are displayed as escaped plain text. The prompt asks for threat IDs,
separates suggestions from recorded facts, and explains that the asset database
is unavailable. Each question is independent. A small model can make mistakes,
omit records, or give weak advice; verify its answers. It has no live web access
or ability to execute actions. Explicit threat IDs and severity words narrow the
records supplied as context; other questions receive the full bundled feed.
The answer includes an expandable list of the actual supplied records for checking
the model's claims. This uses simple context selection, not model training or
vector search. Larger inventories will need more advanced retrieval.
The first answer can take longer while the model loads;
requests time out after three minutes with an actionable error message.

Test coverage includes prompt context, local-only requests, validation, output
escaping, unavailable models/services, and malformed responses. Run:

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

References: [Ollama on Windows](https://docs.ollama.com/windows),
[chat API](https://docs.ollama.com/api/chat),
[Qwen3 model options](https://ollama.com/library/qwen3).

A Flask project template with a clean separation of concerns: routes, services, and models
are kept in their own files/directories so the codebase stays organized as it grows.

## Project Structure

```
project/
├── app.py                 # App factory, entry point
├── config.py               # Environment-based configuration
├── routes/                  # View functions
├── requirements.txt
├── services/                # Business logic and external integrations
│   ├── api_service.py       # Generic outbound HTTP client
│   ├── search_service.py    # Search logic
│   └── ai_service.py        # AI/LLM integration
├── models/                  # Data models
├── templates/                # Jinja2 HTML templates
├── static/                   # CSS, JS, images
├── data/                      # Local data files
└── tests/                      # Test suite
```

## Prerequisites

- Python 3.10+
- Git

## Setup

1. Clone the repository:

   ```bash
   git clone <repository-url>
   cd project
   ```

2. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv

   # macOS / Linux
   source .venv/bin/activate

   # Windows (Command Prompt / PowerShell)
   .venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Running the App

With the virtual environment activated:

```bash
python app.py
```

The app will be available at [http://127.0.0.1:5000](http://127.0.0.1:5000).

By default it runs in development mode. Set `FLASK_ENV=production` to use the production config.

## Configuration

Configuration lives in `config.py` and reads from environment variables:

| Variable            | Description                          |
|---------------------|---------------------------------------|
| `SECRET_KEY`         | Flask secret key                      |
| `API_KEY`             | Key for external API service          |
| `AI_SERVICE_API_KEY`   | Key for AI service integration        |
| `FLASK_ENV`             | `development` or `production`         |

## Testing

With the virtual environment activated:

```bash
python -m pytest tests/

~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

ThreatPulse
Daniel Rowland
IT401 - Web Intelligence Assignment A6

(
## Decision Support

### Decision problem

Threat Pulse helps an analyst decide how to respond to a reported cybersecurity threat while balancing exposure reduction, response speed, and service continuity. A threat alert alone does not explain whether immediate containment, further investigation, or continued monitoring is the most appropriate response. The Decision Support System (DSS) organizes the available intelligence into comparable options and makes the assumptions behind their ranking visible.

### Target user

The target user is a security operations analyst or incident responder who reviews threat records and recommends defensive actions. The analyst remains responsible for confirming the evidence, considering business impact, obtaining approval, and selecting a response.

### Generated recommendation

The analyst opens `/decisions`, selects a bundled threat record, optionally enters an objective or constraint, and assigns weights from 1 to 5 to three criteria: exposure reduction, response speed, and service continuity. The local Ollama model produces a threat summary, an explanation for each response strategy, two or three proposed next steps per strategy, supporting evidence field references, and a statement of uncertainty.

The DSS separately calculates weighted policy scores and identifies the highest-scoring option or tied options. The model generates the explanations; application rules determine the scores. Saving a decision records analyst intent and does not execute commands, block traffic, or modify assets.

### Explanation and alternatives

The interface presents three alternatives side by side:

| Alternative | Intended benefit | Main tradeoff |
| --- | --- | --- |
| Investigate and verify | Corroborate the alert and establish scope before disruption. | Exposure may continue while evidence is gathered. |
| Propose targeted containment | Reduce potential ongoing exposure after confirming scope and obtaining approval. | Restrictions may interrupt legitimate users or services. |
| Monitor and reassess | Preserve service availability while observing activity. | An active threat may remain unaddressed; an owner, review time, and escalation trigger are necessary. |

Each alternative includes AI-generated reasoning, proposed steps, an evidence drawer, and application-defined prerequisites. Analysts may select any strategy, defer for more evidence, or reject all alternatives.

### Confidence

Every comparison displays **Evidence confidence: limited / uncalibrated**. This label describes the limited evidence available to the system. It is not a calculated probability that the model is correct. The weighted policy score measures alignment with selected priorities and assumptions, rather than confidence or measured response effectiveness.

## Decision Workflow Diagram

User Request: select a threat, objective, and priority weights

↓

Retrieve Information: load the selected local threat record and up to three recent reviews for that threat

↓

Generate Intelligence: request a structured comparison from the local Ollama model and validate its output

↓

Explain Recommendation: display the summary, rationale, evidence references, uncertainty, and policy scoring assumptions

↓

Present Alternatives: compare investigation, proposed containment, and monitoring with weighted scores and tradeoffs

↓

User Decision: choose a strategy, defer, or reject all alternatives with a reason

↓

Record Feedback: save usefulness, concerns, and self-reported outcomes alongside the decision

↓

Improve the Next Interaction: supply recent reviewer concerns to a new comparison and let the analyst assess whether the advice improves

## Explainability

### Evidence

The DSS retrieves the selected record from `data/threats.json`. AI-selected supporting fields may include `description`, `indicators`, `severity`, `status`, and `source`. Evidence drawers display their exact saved values and the threat ID. An expandable source snapshot also shows the full record and prior feedback supplied to the model.

A saved comparison preserves the input record, model name, policy version, objective, weights, generated text, scores, and feedback context. This allows an analyst to review the original basis for a recommendation even after a later comparison is generated. An evidence pointer establishes which record field was referenced; it does not prove that the model's interpretation is correct or that the source is independently trustworthy.

### Reasoning

AI explanations connect the selected record to proposed defensive investigation or response steps. The interface also explains a separate, reproducible scoring rule:

Weighted policy score = sum of (criterion score × analyst weight) / sum of analyst weights.

Criterion scores range from 1, least favorable, to 5, most favorable. The baseline exposure reduction / response speed / service continuity scores are investigation 3/3/4, containment 5/4/1, and monitoring 1/2/5. These are application-defined policy assumptions, not empirical measurements. For Contained or Resolved records, containment's exposure reduction becomes 1 and monitoring's becomes 3 because an ongoing exposure has not been established. Severity does not alter these generic strategy scores.

For example, weights of 4 for exposure reduction, 3 for speed, and 5 for continuity produce scores of 3.42 for investigation, 3.08 for containment, and 2.92 for monitoring on an Investigating record. This explains why investigation ranks first under those priorities. Different weights may favor another option. Equal rounded scores are displayed as ties; alphabetical strategy-ID ordering does not indicate an additional preference.

### Recommendation strategy

The strategy combines local AI explanations with transparent rule-based comparison and human review. The optional objective informs generated prose; only explicit weights and recorded status affect scores. Output validation requires all three distinct strategies, bounded explanations and step lists, valid nonempty evidence fields, and no citations to other threat IDs. Invalid structured output is rejected without saving a comparison.

Trustworthy AI principles are supported through source visibility, explicit limitations, inspectable scoring, saved decision history, the ability to disagree, and human control over every action. HTML escaping and DSS form validation reduce interface risks. These protections do not establish semantic accuracy or guarantee safe advice.

## Confidence

### How confidence is determined

The current implementation assigns the same limited / uncalibrated evidence-confidence label to every comparison because each uses one bundled demo record without independent corroboration, live telemetry, current timestamps, or verified business impact. It does not infer confidence from model fluency, severity labels, or the highest policy score. The model separately describes uncertainty and additional evidence that could change the decision.

### Limitations

Threat records are static examples. Relative `first_seen` values are saved labels rather than current incident times. The DSS cannot independently confirm an active attack, affected assets, the reliability of a source, or whether an intervention will succeed. Its local model may invent details, overstate certainty, or omit necessary approvals even when structured output passes validation. Visible prerequisites therefore require evidence checks, scope assessment, and human approval before disruptive actions. Independent corroboration and a labeled evaluation dataset would be needed before introducing calibrated confidence estimates.

## User Feedback

### Feedback captured

Each review records the chosen strategy, deferral, or rejection; a required reason or correction; a usefulness rating from 1 to 5; a main concern; and an observed outcome. Concerns include unsupported claims, unclear explanations, potentially unsafe advice, and missing context. Outcomes are not assessed, helped, no improvement, or worsened. Outcomes are self-reported and are not independently verified. Analysts can revisit a comparison and append another review without replacing its original snapshot or earlier reviews.

### Stored telemetry

DSS interaction records persist locally in `instance/decisions.sqlite3`, separate from the MySQL asset inventory. The `comparisons` table stores the comparison ID, UTC creation time, threat ID, and JSON snapshot. The `reviews` table stores the linked comparison ID, review time, choice, reason, usefulness, concern, and outcome. This is explicit decision and review telemetry; the DSS does not collect click tracking, dwell time, or verified incident-resolution measurements.

The latest three reviews for the same threat become unverified context for future AI explanations. Successful priority weights are remembered in the browser session, and reopening a saved comparison restores its original inputs. Feedback does not retrain the model or silently change policy scores. All app users share the local workspace without individual accounts or access controls, so objectives and reviews should avoid secrets and personal information.

### Future improvements

Future work could add authenticated analyst identities, retention and deletion controls, review of reported unsafe suggestions, verified outcome tracking, and comparisons of recommendation quality before and after feedback. A larger labeled benchmark and analyst studies could help refine scoring assumptions and evidence retrieval. These improvements are proposed work rather than current capabilities.

## Evaluation

### Recommendation usefulness

The evaluation panel reports total saved comparisons, distinct reviewed comparisons, mean reported usefulness, the percentage of reviewed comparisons choosing any highest-scoring strategy, concern counts, and self-reported outcome counts. Only the latest review per comparison contributes to these metrics, preventing repeated reviews of one comparison from inflating the sample. Deferrals and rejections remain in the agreement denominator; tied highest options count as agreement. Empty samples show no rating instead of a fabricated success rate.

These measures help identify whether analysts find the comparison useful and where explanations need correction. Agreement is not proof of accuracy, and a higher acceptance rate does not establish better decisions. Voluntary feedback is subject to selection bias, and self-reported outcomes do not establish causal effectiveness.

### User interaction

The interface supports informed choices through adjustable priorities, a comparison table, evidence drawers, visible tradeoffs, a scoring explanation, and options to disagree or postpone action. Review history preserves the analyst's reasoning. The feedback loop allows an analyst to report a missing consideration, regenerate the comparison, inspect whether the explanation addresses it, and submit a new rating.

During implementation verification, the complete automated suite passed 93 tests. Coverage included scoring sensitivity, inactive-status handling, invalid output rejection, evidence reference validation, persistence, HTML escaping, CSRF protection, feedback reuse, and latest-review metrics. A live request through the running application generated and saved a three-option comparison in approximately 29 seconds. These checks establish technical behavior for the tested cases; they do not constitute a controlled analyst usefulness study or a general performance benchmark.

### Observed limitations

The local model produced structurally valid advice that still needed a clearer approval requirement, demonstrating that schema validation alone cannot establish safe reasoning. The interface therefore includes application-defined prerequisites for each strategy. Generic ordinal scores simplify real operational tradeoffs and lack empirical calibration. Static single-record context cannot establish current incident scope or business impact, and a small local model may repeat advice or make unsupported inferences. Generation time also depends on local hardware and model loading.

A controlled analyst evaluation remains necessary to assess actual decision quality, usability, and improvement over repeated interactions. It should include different priority settings, contained or resolved threats, missing evidence, rejected advice, and service failures, while distinguishing technical correctness from analyst satisfaction and verified security outcomes.
)

~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

ThreatPulse
Daniel Rowland
IT401 - Web Intelligence Assignment FINAL README

# ThreatPulse

* **Student Name:** Daniel Rowland

* **Course:** IT401 — Web Intelligence

## Project Overview

ThreatPulse is a Flask-based cybersecurity intelligence, asset management, and decision-support web application. Designed as a unified analyst workspace, it brings together local threat intelligence feeds, live domain WHOIS/infrastructure lookups, concurrent public web context scraping, a MySQL-backed asset inventory, and an air-gapped local AI Decision Support System (DSS). Rather than forcing analysts to pivot between disconnected tools, ThreatPulse consolidates context retrieval, inventory search, and transparent response-tradeoff evaluation into a single browser interface.

## Problem Statement

Cybersecurity analysts and IT administrators face high alert volumes across fragmented tools. Raw threat indicators and alerts rarely provide immediate context on infrastructure ownership, public web chatter, or affected internal assets. Furthermore, alerts alone do not clarify the operational tradeoffs between immediate containment, deeper investigation, or continued monitoring—leaving responders to weigh exposure reduction, response speed, and service continuity manually without structured decision support.

## Intended Users

* **Security Operations Center (SOC) Analysts & Incident Responders:** Triage threat alerts, enrich indicators with live WHOIS and web context, verify evidence, and evaluate defensive response strategies while retaining human approval over all actions.

* **IT Systems & Infrastructure Administrators:** Maintain an accurate inventory of organizational systems, track asset ownership, environment, and risk levels, and quickly locate systems during security reviews.

## Current Features

* **Unified Workspace & Dashboard:** Central navigation across Dashboard, Assets (`/assets`), Threat Intelligence (`/intelligence`), Domain Lookup (`/domain-lookup`), Local AI Assistant (`/ask`), Decision Support (`/decisions`), and About pages.

* **Asset Inventory CRUD & Search (Aiven MySQL):** Create, read, update, and delete assets with server-side validation, parameterized SQL queries, multi-field keyword search, combined substring/exact filters, clickable column sorting, and 10-row pagination.

* **Threat Intelligence Feed & Search:** Filter local JSON threat records (`data/threats.json`) by text query, severity, status, and source.

* **Live Domain Infrastructure Lookup:** Validate domains and query the APIFreaks WHOIS API for registrar, registration/expiry dates, DNS, and nameserver metadata.

* **Public Web Context & Heuristic Risk Scoring:** Concurrently scrape Bing HTML search results with relevance filtering, text sanitization, source attribution, and heuristic risk scoring.

* **Local AI Question Answering (`/ask`):** Loopback Ollama integration (`qwen3:1.7b`) for grounded Q&A over bundled threat records with expandable context inspection.

* **Explainable Decision Support System (`/decisions`):** Side-by-side comparison of *Investigate and verify*, *Propose targeted containment*, and *Monitor and reassess*, pairing deterministic weighted policy scores with validated local AI rationales, evidence drawers, and append-only analyst review logging.

## External Information Sources

1. **APIFreaks Domain Lookup API (`services/domain_lookup_service.py`):**

   * **Purpose:** Provides live domain infrastructure and WHOIS-style metadata (registrar, creation/expiration dates, nameservers, and DNS records) for user-submitted domains.

2. **Bing Web Search (`https://www.bing.com/search` via `services/web_scraper_service.py`):**

   * **Purpose:** Scrapes publicly available HTML search results to supply supplemental threat context, reference titles, source links, and terms for heuristic risk scoring.

3. **Local Ollama Loopback Service (`http://127.0.0.1:11434` via `services/ai_service.py` & `services/decision_service.py`):**

   * **Purpose:** Provides local, air-gapped LLM inference (`qwen3:1.7b`) for answering threat questions and generating structured response explanations without sending data to external cloud AI providers.

## Technology Stack

* **Backend & Web Framework:** Python 3.10+, Flask, Jinja2 templating, `python-dotenv`

* **Databases & Storage:** Aiven Cloud MySQL (`mysql-connector-python`), local SQLite (`sqlite3` for DSS persistence), JSON (`data/threats.json`)

* **External Integrations & Scraping:** `requests`, concurrent execution (`concurrent.futures`), HTML sanitization and regex/parser utilities

* **Local AI Runtime:** Portable Ollama (`qwen3:1.7b` model)

* **Frontend:** Semantic HTML5, custom CSS (`static/style.css`), server-rendered forms with CSRF protection

* **Testing:** `pytest` (93 automated tests covering routes, SQL retrieval, validation, scraping, and DSS logic)

## System Architecture

ThreatPulse follows a modular **Presentation–Service–Data** separation of concerns:

* **Application Factory & Configuration (`app.py`, `config.py`):** Initializes the Flask app, session secret key, and environment variables.

* **Routing Layer (`routes/main.py`):** Handles HTTP GET/POST requests, trims and validates query/form parameters, enforces CSRF protection on state-changing forms, and renders Jinja2 templates.

* **Service Layer (`services/`):**

  * `asset_service.py`: Manages MySQL connections, schema initialization, input validation, CRUD operations, and parameterized search/sort/pagination queries.

  * `search_service.py`: Loads and filters local threat records from `data/threats.json`.

  * `web_scraper_service.py`: Executes concurrent Bing searches, filters irrelevant snippets, sanitizes HTML, and computes heuristic threat risk scores.

  * `domain_lookup_service.py` / `api_service.py`: Validates domain input and queries APIFreaks with structured error handling.

  * `ai_service.py` / `decision_service.py`: Enforces loopback-only Ollama connections, constructs prompts, validates structured JSON output, and calculates weighted policy scores.

  * `decision_store.py`: Persists immutable comparison snapshots and append-only analyst reviews in SQLite.

* **Data & Persistence Layer:** Hybrid storage combining Aiven MySQL (`assets`), local SQLite (`instance/decisions.sqlite3`), and static JSON (`data/threats.json`).

## Information-Flow Diagram

```
+-----------------------------------------------------------------------------------+
|                                  ANALYST BROWSER                                  |
|   [Dashboard]   [Assets /assets]   [Intel /intelligence]   [Ask /ask]   [DSS]     |
+--------+----------------+--------------------+----------------+-----------+-------+
         |                |                    |                |           |
         v                v                    v                v           v
+-----------------------------------------------------------------------------------+
|                             FLASK ROUTING (routes/main.py)                        |
|             Parameter Parsing | Input Validation | CSRF & HTML Escaping           |
+--------+----------------+--------------------+----------------+-----------+-------+
         |                |                    |                |           |
         v                v                    v                v           v
+----------------+ +--------------+ +--------------------+ +----------+ +-----------+
| AssetService   | | SearchService| | WebScraperService &| | AIService| | Decision  |
| (CRUD, Search, | | (JSON Feed   | | DomainLookupService| | (Local   | | Service & |
|  Sort, Page)   | |  Filtering)  | | (Bing & APIFreaks) | |  Ollama) | | Store     |
+-------+--------+ +------+-------+ +---------+----------+ +----+-----+ +-----+-----+
        |                 |                   |                 |             |
        v                 v                   v                 v             v
+----------------+ +--------------+ +--------------------+ +----------+ +-----------+
|  Aiven MySQL   | | data/        | | External Internet  | | Loopback | | SQLite    |
|  (`assets`)    | | threats.json | | Bing / APIFreaks   | | 127.0.0.1| | decisions |
+----------------+ +--------------+ +--------------------+ +----------+ +-----------+

```

## Database Schema

ThreatPulse uses two relational stores for distinct operational domains:

### 1. Asset Inventory (`assets` table in Aiven MySQL)

Created automatically via `CREATE TABLE IF NOT EXISTS` in `AssetService` using InnoDB and `utf8mb4`, with indexes on `name` and `asset_type`:

| Column | Type | Constraints / Default | Description | 
| ----- | ----- | ----- | ----- | 
| `id` | `BIGINT UNSIGNED` | `PRIMARY KEY AUTO_INCREMENT` | Unique asset identifier. | 
| `name` | `VARCHAR(120)` | `NOT NULL`, Indexed | Required asset hostname or label (duplicates allowed). | 
| `asset_type` | `VARCHAR(40)` | `NOT NULL`, Indexed | Allowed: `Server`, `Database`, `Endpoint`, `Network`, `Storage`. | 
| `owner` | `VARCHAR(120)` | `NULL` | Optional responsible person or team (displays as `Unassigned`). | 
| `environment` | `VARCHAR(80)` | `NOT NULL` | Required deployment environment (e.g., `Production`, `Staging`). | 
| `address` | `VARCHAR(255)` | `NULL` | Optional IP address or network hostname. | 
| `status` | `VARCHAR(32)` | `NOT NULL DEFAULT 'Active'` | Allowed: `Active`, `Maintenance`, `Offline`. | 
| `risk` | `VARCHAR(32)` | `NOT NULL DEFAULT 'Low'` | Allowed: `Critical`, `High`, `Medium`, `Low`. | 
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | Row creation timestamp. | 
| `updated_at` | `TIMESTAMP` | `ON UPDATE CURRENT_TIMESTAMP` | Last modification timestamp. | 

### 2. Decision Support Store (`instance/decisions.sqlite3` in Local SQLite)

| Table | Primary Key | Attributes & Relationships | 
| ----- | ----- | ----- | 
| `comparisons` | `id` (TEXT/UUID) | `created_at` (UTC), `threat_id`, and `snapshot_json` (stores input threat record, model name, policy version, objective, weights, policy scores, AI prose, and prior feedback). | 
| `reviews` | `id` (INTEGER) | Foreign key `comparison_id` -> `comparisons(id)`, `created_at` (UTC), `choice`, `reason`, `usefulness` (1–5), `concern`, and `outcome`. Append-only; never overwrites `comparisons`. | 

*(Note: Threat records remain in `data/threats.json`, and search telemetry for `/assets` is not persisted to a database table.)*

## Search and Retrieval Design

* **Asset Keyword & Multi-Filter Retrieval (`/assets`):**

  * **Keyword Matching:** Splits whitespace-separated terms and builds parameterized MySQL conditions (`LOWER(COALESCE(col, '')) LIKE %s ESCAPE '!'`) across 7 searchable columns (`name`, `asset_type`, `owner`, `environment`, `address`, `status`, `risk`). Fields within a keyword group use `OR`; multiple keywords and active filters combine with `AND`.

  * **Input Escaping:** Wildcard characters (`%`, `_`, `!`) are escaped so user input is matched literally.

  * **Combined Filters:** Substring filters (`name`, `owner`, `address`, `environment`) combine with exact categorical filters (`type`, `status`, `risk`).

  * **Sorting & Pagination:** Column names and directions (`asc`/`desc`) are validated against an allowlist before `ORDER BY`, using ascending `id` as a deterministic tie-breaker. MySQL computes `COUNT(*)` and slices results with `LIMIT 10 OFFSET ?` across page boundaries.

* **Threat Feed & Web Context Retrieval (`/intelligence`):**

  * `SearchService` performs case-insensitive substring matching across `title`, `category`, `source`, and `description`, combined with `severity`, `status`, and `source` filters.

  * `WebScraperService` discards Bing results lacking term overlap with the threat's title, category, or indicators.

## Intelligent Capability

ThreatPulse integrates a local **Ollama** runtime (`qwen3:1.7b`) strictly bound to `http://127.0.0.1:11434` with proxy inheritance disabled, HTTP redirects blocked, and `OLLAMA_NO_CLOUD=1` enforced.

1. **Ask Threat Pulse (`/ask`):** Answers analyst questions grounded in `data/threats.json`. Explicitly separates recorded facts from AI suggestions, cites threat IDs, notes that live MySQL assets are outside its context window, and renders an expandable drawer of the exact source records supplied to the model.

2. **DSS Rationale Synthesis (`/decisions`):** Generates a structured JSON comparison across three response options (*Investigate and verify*, *Propose targeted containment*, *Monitor and reassess*), producing a threat summary, strategy rationales, 2–3 actionable steps per option, referenced evidence field pointers, and an explicit uncertainty statement. Malformed JSON, missing strategies, invalid field pointers, or citations to unrelated threat IDs are rejected before saving.

## Prompt or Context Strategy

* **Context Narrowing (`/ask`):** When a user query mentions explicit threat IDs or severity keywords, context selection narrows the prompt payload to matching records; general queries supply the bundled `data/threats.json` feed.

* **Single-Record Grounding & Feedback Injection (`/decisions`):** Prompts pass only the selected threat record, the analyst's optional objective, and up to the **three most recent analyst reviews** for that threat as *unverified prior context*. This allows the model to address previously flagged omissions or concerns without silently altering historical records or deterministic scores.

* **Guardrail Prompting:** System instructions require structured schema compliance, prohibit inventing external telemetry, and enforce separation between recorded fields and analytical hypotheses.

## Decision-Support Design

The DSS separates **explainable policy math** from **generative AI prose**:

* **Criteria & Weights:** Analysts assign weights (`1–5`) to three criteria: **Exposure Reduction**, **Response Speed**, and **Service Continuity**.

* **Deterministic Policy Scoring:**
  

  $$
  \text{Weighted Policy Score} = \frac{\sum (\text{criterion\_score} \times \text{analyst\_weight})}{\sum \text{analyst\_weights}}
  $$

* **Baseline Criterion Matrix (1–5 scale, higher = more favorable):**

| Alternative | Exposure Reduction | Response Speed | Service Continuity | Core Tradeoff | 
| ----- | ----- | ----- | ----- | ----- | 
| **Investigate and verify** | 3 | 3 | 4 | Establishes scope before disruption; exposure continues during verification. | 
| **Propose targeted containment** | 5 *(1 if Contained/Resolved)* | 4 | 1 | Halts active exposure rapidly; risks interrupting legitimate services. | 
| **Monitor and reassess** | 1 *(3 if Contained/Resolved)* | 2 | 5 | Preserves full service availability; requires escalation triggers. | 

* **Human-in-the-Loop & Uncertainty:** Every comparison displays **`Evidence confidence: limited / uncalibrated`** because recommendations rely on a single static record without live telemetry. Analysts can inspect raw evidence drawers, review hardcoded approval prerequisites, adopt any strategy, defer for more evidence, or reject all alternatives. Saving a decision records intent only and never executes automated network or system changes.

## Telemetry and Feedback

* **DSS Decision & Review Telemetry (`instance/decisions.sqlite3`):**

  * Captures explicit analyst choices (strategy selected, deferred, or rejected), required written rationale/corrections, usefulness ratings (`1–5`), primary concern categories (*unsupported claims*, *unclear explanations*, *potentially unsafe advice*, *missing context*), and self-reported outcomes (*not assessed*, *helped*, *no improvement*, *worsened*).

  * The evaluation panel aggregates saved comparisons, distinct reviewed comparisons, mean usefulness, agreement with highest-scoring options (including ties, with deferrals/rejections in the denominator), concern counts, and outcome counts. Only the **latest review per comparison** contributes to metrics to prevent sample inflation.

* **Asset Search Telemetry:** Structured query logging, click tracking, and search-history persistence for `/assets` are not yet implemented.

## Installation Instructions

1. **Clone the repository:**

   ```
   git clone https://github.com/danielrowland578/drowland-it401-final-project.git
   cd drowland-it401-final-project
   
   ```

2. **Create and activate a virtual environment:**

   ```
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   # On macOS/Linux: source .venv/bin/activate
   
   ```

3. **Install Python dependencies:**

   ```
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   
   ```

4. **Set up the local portable Ollama runtime and model (for `/ask` and `/decisions`):**

   ```
   .\.venv\Scripts\python.exe scripts/setup_local_ai.py
   .\scripts\start_local_ai.ps1
   .\.local-ai\runtime\ollama.exe pull qwen3:1.7b
   
   ```

5. **Configure environment variables:** Create a `.env` file in the project root (see table below; do not commit `.env`).

## Environment Variables

| Variable | Required | Default | Purpose | 
| ----- | ----- | ----- | ----- | 
| `MYSQL_HOST` | Yes (for Assets) | — | Aiven MySQL service hostname. | 
| `MYSQL_PORT` | No | `3306` | Aiven MySQL port. | 
| `MYSQL_DATABASE` | Yes (for Assets) | — | Target database name in Aiven MySQL. | 
| `MYSQL_USER` | Yes (for Assets) | — | MySQL username with table creation and CRUD privileges. | 
| `MYSQL_PASSWORD` | Yes (for Assets) | — | MySQL user password. | 
| `MYSQL_SSL_CA` | No | — | Optional path to CA certificate for TLS verification. | 
| `APIFREAKS_API_KEY` | Yes (for Domain Lookup) | — | API key for APIFreaks WHOIS lookups (`API_KEY` supported as fallback). | 
| `SECRET_KEY` | Recommended | Dev fallback | Flask session and CSRF signing secret. | 
| `FLASK_ENV` | No | `development` | Application environment (`development` or `production`). | 
| `OLLAMA_URL` | No | `http://127.0.0.1:11434` | Loopback URL for the local Ollama service. | 
| `OLLAMA_MODEL` | No | `qwen3:1.7b` | Local Ollama model tag used for Q&A and DSS. | 

## Migration Instructions

* **MySQL (`assets` table):** No external migration tool (such as Alembic) is required. Ensure the database specified by `MYSQL_DATABASE` exists on your Aiven MySQL instance; `AssetService` automatically executes `CREATE TABLE IF NOT EXISTS assets (...)` upon the first request to `/assets`. *(Note: Modifying columns on an already-created table requires manual `ALTER TABLE` statements.)*

* **Optional Demo Data Seeding:** Populate 30 fictional documentation-range assets (`demo-*`) into MySQL:

  ```
  .\.venv\Scripts\python.exe scripts/seed_demo_assets.py
  
  ```

* **SQLite (`instance/decisions.sqlite3`):** Automatically created and initialized by `DecisionStore` on the first visit or submission to `/decisions`.

## Instructions for Running the Application

1. **Start the local Ollama service** (if not already running in the background):

   ```
   .\scripts\start_local_ai.ps1
   
   ```

   *(If blocked by PowerShell execution policy, run: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start_local_ai.ps1`)*

2. **Start the Flask server:**

   ```
   .\.venv\Scripts\python.exe app.py
   
   ```

3. **Access the application:** Open <http://127.0.0.1:5000> in your browser:

   * Dashboard: `/`

   * Asset Inventory: `/assets`

   * Threat Intelligence: `/intelligence`

   * Domain Lookup: `/domain-lookup`

   * Ask Threat Pulse (Local AI): `/ask`

   * Decision Support System: `/decisions`

## Screenshots

Project screenshots documenting each development milestone are stored in the repository root:

* **A1 — Initial Workspace & Intelligence Views:** `image.png`, `image-1.png`, `image-2.png`, `image-3.png`, `image-4.png`

* **A2 — APIFreaks Domain Lookup & Bing Web Scraping:** `image-5.png` through `image-9.png`, `image-12.png`

* **A3 — Aiven MySQL Service & Asset CRUD Operations:** `image-13.png` through `image-22.png`

* **A4 — Asset Keyword Search, Combined Filters, Pagination & Sorting:** `image-23.png` through `image-32.png`

*(Placeholder: Add A5 `/ask` and A6 `/decisions` interface screenshots here once captured from the live workspace.)*

## Testing and Evaluation Summary

* **Automated Test Suite (`pytest`):**
  Run all tests with:

  ```
  .\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
  
  ```

  * **93 passing automated tests** covering Flask routes, MySQL search/filter/sort/pagination SQL generation, wildcard escaping, CRUD input validation, Bing scraper parsing/relevance filtering, APIFreaks error handling, local AI loopback enforcement, HTML escaping, CSRF protection, DSS policy scoring sensitivity, structured JSON rejection, and latest-review metric aggregation.

* **Retrieval & DSS Benchmarks:**

  * **Search Fixture Evaluation:** Achieved **1.0 precision and 1.0 recall** across 4 positive multi-keyword/combined-filter test queries and verified empty-set rejection on incompatible filter combinations, plus live MySQL verification across 36 records (4 pages).

  * **Live DSS Verification:** End-to-end local Ollama generation and SQLite persistence completed in **\~29 seconds** on local hardware.

  * **Evaluation Limitations:** Automated tests verify technical correctness and safety guardrails; a controlled human analyst study with a larger labeled dataset remains to be conducted.

## Security and Ethical Considerations

* **Parameterized SQL & Wildcard Escaping:** All MySQL queries bind user parameters separately from SQL text and escape `LIKE` wildcards (`%`, `_`, `!`), while `ORDER BY` clauses strictly enforce column allowlists.

* **CSRF & XSS Protections:** State-changing DSS POST forms require session CSRF tokens, and all model-generated prose and scraped snippets are HTML-escaped prior to rendering.

* **Air-Gapped Local AI Transport:** `AIService` rejects non-loopback URLs, disables HTTP proxy inheritance, blocks redirects, and sets `OLLAMA_NO_CLOUD=1` so sensitive analyst objectives never leave the local machine.

* **Human-in-the-Loop Governance:** Recommendations are strictly advisory; ThreatPulse cannot execute shell commands, block network traffic, or alter infrastructure automatically.

* **Responsible Scraping & Attribution:** Bing queries use bounded concurrency and short timeouts, access only public search HTML, preserve source links/titles for attribution, and treat scraped text as unverified context.

## Known Limitations

* **Disconnected Data Silos:** Threats remain in static `data/threats.json` rather than MySQL, so the DSS cannot correlate threats with live organizational assets or real-time telemetry.

* **Substring Search Constraints:** Asset search relies on leading-wildcard `LIKE` queries rather than full-text indexes or semantic embeddings, which limits synonym matching and index efficiency at scale.

* **Uncalibrated Evidence Confidence:** Because DSS comparisons rely on single static threat records without external corroboration, all recommendations are labeled `limited / uncalibrated`.

* **No Authentication or Access Control:** All users share the local workspace without individual logins, role-based access control (RBAC), or per-user audit trails.

* **No Search Telemetry Persistence:** Asset search queries and zero-result searches are not logged for retrieval analytics.

## Future Improvements

1. **Unified Database & Asset-Threat Correlation:** Migrate `data/threats.json` and domain/web enrichment into MySQL and link threats to affected `assets` via foreign keys.

2. **Full-Text & Semantic Retrieval:** Evaluate MySQL `FULLTEXT` indexes and vector embeddings for synonym-aware threat/asset search, backed by a larger human-labeled evaluation benchmark.

3. **Search Telemetry & Query Analytics:** Persist privacy-scrubbed search events (query, filters, result count, latency) to identify zero-result queries and guide autocomplete suggestions.

4. **Authentication & Multi-User Governance:** Add analyst accounts, RBAC, retention/deletion controls for DSS reviews, and audited approval workflows.

5. **Controlled Analyst Evaluation:** Conduct structured user studies comparing recommendation usefulness and decision quality before and after feedback loops.

## System Evolution Reflection

### What foundation was created in A1?

A1 established the core Flask application structure (`app.py`, `routes/`, `templates/`, `static/`) and the initial cybersecurity analyst workspace. It introduced the dashboard, threat intelligence view, and local JSON threat store (`data/threats.json`), creating a clean separation between routing, presentation templates, and data storage.

### How did A2 expand the application’s information sources?

A2 transitioned ThreatPulse from relying solely on static local records to integrating live external intelligence. It added `DomainLookupService` to query the APIFreaks WHOIS API for live domain infrastructure metadata and `WebScraperService` to concurrently scrape Bing HTML search results, extract relevant snippets, attribute sources, and compute heuristic web risk scores.

### Why was persistence necessary in A3?

In A1 and A2, data changes could not survive application restarts, making true inventory management impossible. A3 integrated Aiven Cloud MySQL (`AssetService`), enabling persistent CRUD operations for organizational assets so analysts and administrators could reliably track systems, owners, environments, and risk levels across sessions.

### How did A4 improve access to stored information?

As the asset inventory grew, scanning an unsorted table became impractical. A4 transformed `/assets` into a full information-retrieval interface by adding multi-field keyword search (`AND`/`OR` logic across seven columns), combined substring and exact filters, allowlisted column sorting with deterministic tie-breakers, and database-level 10-row pagination.

### What intelligence was added in A5?

A5 introduced local, privacy-preserving generative AI through `/ask` ("Ask Threat Pulse"), integrating a portable Ollama runtime (`qwen3:1.7b`) over a strict loopback connection. Analysts could ask natural-language questions grounded in the bundled threat feed while inspecting the exact source records passed to the model.

### How did A6 make the intelligence more useful to a person?

While A5 could summarize threats, it did not help analysts weigh operational tradeoffs. A6 added the Decision Support System (`/decisions`), pairing transparent, user-weighted policy scores (*Exposure Reduction*, *Response Speed*, *Service Continuity*) with structured AI explanations across three concrete strategies (*Investigate*, *Contain*, *Monitor*), explicit uncertainty labels, evidence drawers, and an append-only review loop that feeds prior analyst concerns into subsequent generations.

### Which architectural decision had the greatest effect?

**Decoupling deterministic policy scoring and persistence from LLM prose generation** (alongside the modular `services/` layer) had the greatest impact. By keeping SQL queries, weighted decision math, schema validation, and human approval prerequisites in deterministic Python code—while restricting the local LLM to bounded, inspectable explanations—the application remained reliable, auditable, and safe even when the small local model produced imperfect reasoning.

### What was the most significant limitation?

The most significant limitation is the **isolation of static threat records from the live MySQL asset inventory** (combined with the lack of live telemetry). Because threats reside in `data/threats.json` and the DSS evaluates one static record at a time without querying which internal servers or databases are affected, every recommendation remains `limited / uncalibrated` regarding real organizational blast radius.

### What would A7 include if four additional weeks were available?

With four additional weeks, A7 would focus on **unifying data silos and grounding AI in live asset context**:

1. **Weeks 1–2 (Unified Schema & Correlation):** Migrate threats and enrichment snapshots into Aiven MySQL, add an `asset_threats` junction table to map indicators to internal assets, and implement structured search telemetry.

2. **Weeks 3–4 (Context-Aware DSS & Analyst Evaluation):** Upgrade the DSS prompt pipeline to automatically retrieve affected MySQL assets so containment tradeoffs reflect real business impact (e.g., production databases vs. dev endpoints), add user authentication, and run a structured evaluation with SOC analysts.