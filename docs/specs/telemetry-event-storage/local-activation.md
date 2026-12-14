# Activación del stack local — 2026-12-09

Estado: **IMPLEMENTED / TESTED / VERIFIED_FOR_LOCAL_SYNTHETIC_SCOPE**.
Autorización: el desarrollador respondió «continua» a la solicitud concreta de
actualizar sólo el backend y aplicar 0014 en la base local existente. No incluye
commit,push,PR,frontend ni uso real/piloto/producción.

## Preflight y recuperación

Rama:`feature/telemetryEventStorage`; baseline/HEAD/main/origin main conservan
`5b7f17b90b9437cb40fa9ac2a5d1cc8f087952d1`. Los cambios de implementación/SDD
preexistentes se conservaron; no se modificó código funcional en esta activación.

Stack:`healthcore-inventory-validation`, APP_ENVIRONMENT=development. Antes de
actuar se comparó Compose en memoria con la configuración del contenedor activo:
conexiones,autenticación,telemetría y RAG coincidían. No se imprimieron valores de
secretos ni se modificaron `.env`,Compose,locks o infraestructura.

La base tenía 0013,23 tablas, 2 clínicas dev-*,3 productos SYN-*,6 movimientos,
10 registros de auditoría de inventario y 0 incidencias. Conteos de clínicas,
productos y motivos de movimientos ajenos a marcadores sintéticos:0. Esto se
contrasta con la documentación del prototipo sintético; no constituye detección
universal de PHI ni certificación de cumplimiento. Se consultaron sólo metadatos
y agregados,sin exponer texto de negocio o identificadores de pacientes.

Volumen preservado:
`healthcore-inventory-validation_mvp-postgres-data`.
Dump custom de recuperación conservado fuera de Git:
`/private/tmp/hc-telemetry-local-activation-q18amybb/database-before.dump`.
Directorio 0700,archivo 0600,67244 bytes; pg_restore --list leyó 139 entradas del
manifest. El SHA-256 está en [local-activation.json](local-activation.json).
No se restauró el dump sobre la base ni se ejecutó downgrade/purga/reset.

Imagen previa conservada como
`localhost/healthcore-telemetry-baseline:20261209-42a85b0ef288`.
Su ID y el de la imagen activa nueva figuran en la evidencia JSON; las imágenes
anteriores no se eliminaron. Una eventual reversión de código requiere acción
autorizada y debe conservar tabla/eventos; el stub anterior dejaría de persistir.

## Operaciones ejecutadas

1. Backup privado y revisión del manifest,antes de cambios de esquema.
2. `podman compose ... build backend`: sólo imagen backend. Dockerfile no
   modificado; dependencias instaladas desde el lock existente. La imagen usa
   Python 3.12.16,Pydantic 2.13.5,SQLAlchemy 2.1.1 y asyncpg0.31.0.
3. Contenedor efímero con la imagen nueva,en la red del proyecto y con la
   conexión vigente: `uv run --no-sync alembic upgrade 0014_telemetry_events`.
   Alembic confirmó 0013→0014. No se ejecutó db-init ni seeds.
4. Confirmación SQL de los 3 índices requeridos más PK y conteos de todas las
   tablas previas iguales a los de preflight.
5. `podman compose ... up --no-deps --no-build -d backend`: sólo reemplazó
   backend; DB,Qdrant,web,Next y Nginx conservaron IDs/volúmenes y siguieron activos.

Comandos reales:

```sh
services/central-api/.venv/bin/python /private/tmp/hc-telemetry-local-preflight.py
podman tag 42a85b0ef2885202b267481024c6f1e4650f5ae68cc65e0f187f4760a48b49b8 localhost/healthcore-telemetry-baseline:20261209-42a85b0ef288
podman compose -p healthcore-inventory-validation -f docker-compose.yaml build backend
services/central-api/.venv/bin/python /private/tmp/hc-telemetry-local-migrate.py /private/tmp/hc-telemetry-local-activation-q18amybb/state.json
podman compose -p healthcore-inventory-validation -f docker-compose.yaml up --no-deps --no-build -d backend
services/central-api/.venv/bin/python /private/tmp/hc-telemetry-local-smoke.py /private/tmp/hc-telemetry-local-activation-q18amybb/state.json
```

Copias de los adaptadores ejecutados:
[preflight](qa/local_preflight.py),[migración](qa/local_migrate.py),
[smoke](qa/local_smoke.py). Nunca imprimir/copy-paste secretos de contenedores;
el estado privado no contiene credenciales y el dump no se incorpora al repo.
Estas herramientas son específicas del stack local aprobado,no recetas de
despliegue productivo. No repetir automáticamente un preflight que espera0013
si la base ya está en 0014.

## Comprobación funcional y preservación

| Criterio | Resultado observado |
|---|---|
| `/health` y `/status` |HTTP 200,DB connected;backend healthy |
| `/telemetry/context` |HTTP 200 con JWT de desarrollo sintético existente |
| POST lote mixto |HTTP 200 exactamente `{"received":7}` |
| Persistencia SQL independiente |5 UUID de eventos válidos presentes:4 navigation_viewed y1 frontend_timing_measured |
| Inválidos |2 rechazados;eventId del objeto con propiedad desconocida ausente de DB |
| Mapping |service backoffice,level info,message NULL,value 0.125;sin userId/sessionId/password/requestId en tags HTTP |
| Envelope inválido |HTTP 422 |
| Petición sin autenticación |HTTP 401 |
| Web y backoffice |HTTP 200 en localhost:3000 y localhost:3001/next |
| Negocio |Conteos de todas las tablas anteriores preservados;3 productos/6 movimientos/10 auditorías/2 clínicas |
| Otros servicios |Mismos IDs de DB,Qdrant,frontend,backoffice y backoffice-next |
| Configuración/source |Frontend/modelos/contratos 140 hashes intactos;sin edición de .env/Compose/locks/auth policies |

El primer smoke recibió 200 pero su aserción de cabecera era sensible a
mayúsculas; el servidor devolvía cache-control correctamente en minúsculas.
Se corrigió sólo el harness y se repitió con UUID nuevos. Los eventos del primer
intento no se borraron. Los 5 eventos acreditados en JSON corresponden al intento
final; no son el total de la tabla,que también recibe diagnósticos/health y el
primer lote. No se ejecutó la suite completa contra esta base existente.

## Estado posterior y límites

Almacenamiento operativo en la API local habitual:
`http://localhost:8080/telemetry/events`.
La incidencia previa del origen interno de config Next sigue fuera de alcance;
no se modificó frontend. Las colas siguen best effort y los reenvíos pueden
duplicar filas. Retención,privilegios runtime para uso real y revisión de Claire
siguen pendientes antes de datos personales/piloto/producción. No hubo commits,
push ni PR remoto.
