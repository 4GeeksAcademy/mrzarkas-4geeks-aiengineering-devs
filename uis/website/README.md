## Unified local Compose

`docker-compose.yaml` is the sole active configuration; no Next.js override is required. The default project is `healthcore-inventory-validation`, preserving its existing database volume. Website: http://localhost:3000; Next.js backoffice: http://localhost:3001/next; API: http://localhost:8080/docs. Nginx redirects the backoffice root to Next.js and preserves legacy `/index.html` and `/management/` routes. Both Next.js apps use the same internal API at `http://backend:8000`. Inventory is available at `/next/inventory`.

Ports are read from .env: API_PORT=8080, FRONTEND_PORT=3000, BACKOFFICE_PORT=3001. BACKEND_URL=http://backend:8000 is internal; BACKOFFICE_URL=http://localhost:3001/next is browser-facing. Restart from the repository root with:

```sh
podman compose -f docker-compose.yaml up --build -d
```

For a fresh instance, supply your own approved environment values; never copy secrets into documentation. Do not delete database volumes.

The existing volume is `healthcore-inventory-validation_mvp-postgres-data`; both project and volume names determine its identity. A different `-p` creates an independent stack and volume. Verify the intended volume before starting `db-init`. `BACKOFFICE_URL` must be the base `/next` URL, without a screen suffix. The `.yaml` filename and default Next.js integration are explicitly authorized exceptions to the preserved historical `.yml` guidance. Current validation: [report](../../docs/specs/monorepo-architecture-restoration/current-validation-report.md).

# Integrated HealthCore environment

One Compose project shares the API and PostgreSQL across the Next.js page,
operational incidents and Management. Local synthetic-data prototype without
patient data, not approved for pilot or production.

## Start

From the monorepo root:

```sh
podman compose up --build -d
```

With Docker active, use `docker compose up --build -d`. The local `.env` is
configured. On a fresh checkout, copy `.env.example` to `.env` and fill every
variable before starting. Never upload `.env`.

Startup applies existing migrations and synthetic seeds to the shared database.
The database is no longer empty: integration supersedes the original minimal
exercise scope. No volumes are deleted and no historical data is imported.
The verified project-scoped volume is retained; changing the project name selects another volume.

## Applications

| Application | Local URL |
| --- | --- |
| Next.js status page and links | http://localhost:3000 |
| Operational incidents | http://localhost:3001/next/incidents |
| Management | http://localhost:3001/next/management/catalogs |
| API and PostgreSQL status | http://localhost:8080/status |
| OpenAPI | http://localhost:8080/docs |

Next.js fetches `http://backend:8000/status` on the server without caching, with
a five-second timeout. The backend uses `db:5432`. Incidents and Management
share origin 3001 and existing authorization controls. Their screens require
the local API URL and a development JWT; see the existing API guide.

| Variable | Local value / Valor local |
| --- | --- |
| POSTGRES_DB | healthcore_stack |
| POSTGRES_USER | healthcore_stack |
| POSTGRES_PASSWORD | openssl rand -hex 32 |
| DATABASE_URL | postgresql+asyncpg://USER:PASSWORD@db:5432/DATABASE |
| BACKEND_URL | http://backend:8000 |
| APP_ENVIRONMENT | development |
| JWT_SECRET_KEY | openssl rand -hex 32 |
| API_PORT | 8080 |
| FRONTEND_PORT | 3000 |
| BACKOFFICE_PORT | 3001 |
| BACKOFFICE_URL | http://localhost:3001/next |

Use the same user, password and database in DATABASE_URL as above. Generate
each secret separately; never reuse credentials from another environment.
Compose defaults to the browser-facing base http://localhost:3001/next and the internal API http://backend:8000; environment values can override both. Update BACKOFFICE_URL when changing the backoffice port. Legacy static UI CORS explicitly allows development ports 8080 and 3001; other origins require review.
Node 24 and Python 3.12 are installed in images; the first build requires
Internet. Python uses uv and Next.js uses pnpm.

## Checks and stop

```sh
podman compose ps
podman compose logs -f
curl --fail http://localhost:8080/status
curl --fail http://localhost:3000
curl --fail http://localhost:3001
curl --fail http://localhost:3001/next/management/catalogs
podman compose down
```

`db-init` exits successfully after preparing the database; the other five
services stay running. `test` only runs through its explicit profile.
Avoid `down -v` when preserving the database. The
`docker-compose.operational-incidents.yml` file is a historical configuration
copy; it is no longer needed to start this project.

[Español](./README.es.md).


## HealthCore Digital landing

The homepage has a corporate header, welcome hero, cards for existing
Operational incidents and Management, an institutional introduction and footer.
Tool links now open the Next.js backoffice. Inventory is implemented in the Next.js backoffice at `/next/inventory`; the corporate homepage retains its existing two tool cards. A small footer indicator preserves the existing
server-side /status connectivity check.

Styles use native Next.js CSS Modules (`app/page.module.css`), system fonts,
visible keyboard focus and reduced-motion support. The hero uses the locally
provided `app/assets/imgs/AdobeStock_2207054294.jpeg` through next/image. Its
original file is unchanged; images and fonts need no external runtime services.

Validate the production build with `podman compose build frontend`. To preview
only this change, use `podman compose up -d --no-deps frontend` and open port
3000. No backend or database initialization is needed for this UI refresh.
The existing package scripts provide build/dev/start; no lint or test script
is configured. Verify desktop/mobile layouts, keyboard navigation and both
tool links in a browser.

Validation performed: production build passed; the homepage, both tool URLs
and all nine referenced resources returned HTTP 200. Desktop was visually
reviewed. Full mobile visual review, keyboard traversal and console review
remain pending because concurrent Chrome focus changes prevented completion.
Lint and tests were not run because no scripts are configured.

## Performance audit

The hero retains next/image optimization, intrinsic dimensions and preload,
with explicit `fetchPriority="high"` for its LCP request. Reproducible production
measurements and browser screenshots are in `../../audit/`; see `../../AUDIT.md`.
`app/icon.svg` supplies the existing HealthCore mark through Next.js icon
metadata, avoiding the browser's failed default favicon request.
`app/section-heading.js` shares the institutional eyebrow/h2 structure for
tools and About, preserving section IDs, heading levels and CSS Modules.
Audit follow-up: automated browser checks completed for 1350/393px layouts,
keyboard skip navigation, both destinations, image loading and uncaught errors;
see `../../audit/steps/05-section-heading/browser-checks.json` and `../../REPORT.md`.

## Internal incident history

`/internal/incident-history` is a separate read-only synthetic-development view.
Enter a development JWT and incident UUID; the existing API authorizes both
history reads. The same-origin `/api/incident-history` read-through avoids
changing CORS and uses private/no-store responses. Credentials stay in memory;
disconnect clears them and cancels pending requests. No patient data is allowed.
Timeline and event details use next/dynamic only after querying/selecting an
event. Timeline memoizes the immutable status/assignment-history merge and sort;
selection changes reuse it. The public homepage and native backoffice are unchanged.
A lazy-load failure offers a reload; credentials must be entered again.
Build: `podman compose build frontend`. Pure calculation/private forwarding tests:
`node scripts/test_caching_frontend.mjs` from
root. Chrome loading/recovery and React Profiler reuse checks passed with synthetic fixtures; see ../../docs/CACHING_REPORT.md for comparison results and limitations.
