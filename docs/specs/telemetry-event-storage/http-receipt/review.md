# Resultado del incremento HTTP de tres contadores

Fecha: 2026-12-15. Rama: `feature/telemetry-http-receipt`; baseline `de9457e24120e1fbc091c11383c3aa6526f53063`. Autorización del propietario: «autorizo este nueva propuesta, adelante», tras aprobar PostgreSQL y TypeAdapter y revisar los cambios de backend, cliente, contratos, pruebas y activación coordinada.

**PASS para implementación, validación y activación local sintética autorizadas.** El endpoint devuelve exactamente received/stored/rejected después del commit; el cliente acepta ambos formatos durante transición y no reenvía un lote mixto correctamente reconocido. El modelo original de eventos, las tres copias del catálogo1.3.0, la tabla/migraciones, el pool y los recibos internos se conservan.

## Cambios

TelemetryStorageReceipt es un modelo HTTP separado, con enteros no negativos e invariante received=stored+rejected. El router devuelve StorageResult confirmado después de commit. TelemetryReceipt interno mantiene sólo received, por lo que ServerQueue y sinks no cambian. El cliente valida las claves exactas, tamaño del lote y cuentas; mantiene aceptación del ACK legacy para actualizar cliente antes que backend.

OpenAPI cambia únicamente la referencia de respuesta de POST/telemetry/events y añade su componente; no se refrescan contratos ajenos. Los tipos generados, las pruebas y los seis README bilingües se actualizan. TEL-STO-005/008 y AC-STO-03/08 se modifican expresamente con trazabilidad aditiva; las decisiones anteriores siguen como historia. La excepción frontend de este incremento está autorizada y no se presenta como cero cambios frontend.

## Validación

| Comprobación | Resultado ejecutado |
| --- | --- |
| Python enfocado inicial | 148 passed |
| Backend completo PostgreSQL16 nuevo/tmpfs | 849 passed, 0 failures/errors/skips,22.99s |
| Cliente Node | 90 passed,0fail/skip; incluye12casos nuevos deACKcorrecto,parcial,totalrechazo,malformados ytransición |
| NextNode24 | 78 tests en10archivos; types:check/typecheck ybuildPASS |
| OpenAPI/tipos | Modelo nuevo exacto; diff limitado a respuesta/componente ytiposgenerados |
| E2E aislado Chrome | Inventario in/out201/201, técnicoHTTP2/2/0, mixtoHTTP5/3/2; SQLindependiente3filasválidas/saldo4 |
| Transición habitual | Primero cliente nuevo conACKlegacy2; después backendnuevo conACK2/2/0 ymixto5/3/2,0pageerrors |
| SQL habitual independiente | Siete eventIds exactos de transición/mixto,una fila porId; tags sinuser/session/requestId |
| Preservación local | Head0014,1incidencia,3artículos,6movimientos,1lote intactos; sóloNext/backend recreados;DB/Qdrant/web/proxy/db-init IDs/imágenes/montajes intactos; .envhashigual |

El primer backend completo falló en dos expectativas de diagnóstico todavía received-only (847pass/2fail). Se corrigieron al contrato aprobado y se repitió la suite en una base nueva. El primer build QA terminó con fallo del subproceso TypeScript bajo768MiB; las mismas fuentes pasaron con1200MiB/CPUacotada, sin desactivar checks. La generación local de tipos usó Node22 con advertencia de engine; la validación final de tipos/build se ejecutó en Node24. No se anuncian esos intentos iniciales como PASS.

## Activación y recuperación

Se construyó Next runtime con su Dockerfile existente y contexto limitado, sin red ni dependencias nuevas. El backend se construyó sobre la imagen anterior copiando sólo router.py ystorage_schemas.py; Config(User/WorkingDir/Cmd/Entrypoint/Env/Ports) permanece igual. Una candidata preliminar obtenida mediante commit de contenedor añadía `container=podman`; fue sustituida por el build mínimo antes de activar.

Las candidatas se comprobaron por hashes/modelos y dry-run. Se recreó únicamente backoffice-next, se recargó DNS de Nginx existente y Chrome confirmó compatibilidad con el backend antiguo. Después se recreó sólo backend y se repitieron navegador/mixto/SQL. No se ejecutaron migraciones o seeds contra la base habitual. Se conservan las imágenes activas y las etiquetas de recuperación registradas en activation-results.json.

## Revisión de entrega

Se consultaron contexto obligatorio, Rules relevantes y guías existentes. validate-delivery se aplica a este incremento autorizado: contexto/negocio/arquitectura/Rules, aprobación del contrato/frontend, seguridad sintética, pruebas, criterios, diff y evidencia verificados. Las fuentes protegidas ajenas al alcance y los informes históricos no cambian. El staging queda vacío y no hay commits, push o PR funcionales realizados.

La evidencia satisface el requisito de body de tres campos. PostgreSQL/TypeAdapter y la excepción frontend permanecen autorizados por el propietario; no se atribuye aceptación formal del evaluador. El PR histórico publicado describe una fase anterior y no contiene estos cambios funcionales todavía.

Límites conservados: clientes antiguos abiertos deben recargar la página; retries por respuesta perdida aún pueden duplicar eventos porque no hay dedup/outbox. Los permisos owner DB no equivalen a enforcement append-only. Datos exclusivamente sintéticos; sin autorización clínica/productiva o certificación normativa.

Fuentes: [plan](plan.md), [resultados](results.json), [JUnit](backend-tests.xml), [E2E aislado](e2e-result.json), [activación/SQL](activation-results.json). Recursos QA propios retirados; la limpieza final del directorio privado y comprobaciones de preservación se registran en results.json.

Comprobación final: 22 rutas modificadas dentro del alcance autorizado y738archivos previos restantes intactos; el parche Next preexistente se conserva, con sus README ampliados sin sobrescribir contenido. Enlaces locales, JSON, JUnit849sinfallos/skips, hashes de evidencia y `git diff --check` correctos; staging vacío y HEADsin nuevos commits. Recursos QA y directorio privado con credenciales temporales retirados; imágenes activas/de recuperación retenidas. No quedan tareas de implementación, validación o activación local de esta propuesta pendientes.
