# Discovery y baseline

Contexto: CONTEXT, AGENTS, Memory Bank obligatorio, índices, Rules 01–09 según alcance, convenciones, README y arquitectura actuales; originales EX01–04 leídos íntegramente en orden. Fuentes en source-manifest. Código real prevalece sobre rutas históricas de Memory Bank: API services/central-api, web uis/website y backoffice independiente.

API FastAPI/Pydantic (unión discriminada TypeAdapter), SQLAlchemy/asyncpg, Alembic y PostgreSQL16; captura HMAC/Bearer y productores post-commit. Persistencia actual INSERT por lote, ocho columnas/índices normativos. No dedup persistente ni received_at. Inventario dispone de movimientos, lotes y umbrales; no coste, moneda, categoría, departamento ni caducidad en modelos. No existe reporte técnico. No Prefect ni reporting de negocio.

Baseline reproducible: qa/run_validation.py con PostgreSQL tmpfs etiquetado, DB independientes, sin montar volúmenes previos ni leer .env. Antes de cambios: 849 passed, 0 skips, 19.12s. Migraciones fresh, 0013→0014, upgrade repetido y rollback vacío aislado pasan. baseline.xml se conserva en este expediente.

Autorización: solicitud adjunta autoriza remediación, nuevas migraciones necesarias, PostgreSQL, aislamiento, reporte y Pandas. No implica aprobación de reglas de negocio ausentes ni gobernanza real. Mantener fuentes originales, Memory Bank, Rules, secretos, CI y despliegue. No modificar migraciones anteriores. Commit condicionado a validaciones; no publicación automática.
