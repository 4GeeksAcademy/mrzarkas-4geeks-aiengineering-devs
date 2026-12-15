# ADR — Telemetry Event Storage

Fecha: 2026-12-09. Los ADR aceptados autorizan decisiones descritas, no implementación, datos reales, infraestructura ni producción.

## ADR-001 — PostgreSQL local sustituye Supabase

Estado: **ACCEPTED_FOR_DESIGN**, decisión ARCH-001 explícita del prompt.

Contexto: el ejercicio pide persistencia relacional, JSONB, índices y transacciones. Ya existe PostgreSQL 16, SQLAlchemy async/asyncpg y Alembic. No se necesitan servicios gestionados ni API Supabase.

Decisión: usar PostgreSQL nativo local y la infraestructura del repositorio, sin SDK Supabase ni proveedor nuevo. Equivalencia funcional para esta tabla: UUID/default gen_random_uuid, TIMESTAMPTZ, NUMERIC, JSONB, B-tree/GIN y commit/rollback ACID. No afirmar equivalencia de Auth, Storage, Realtime ni operación gestionada de Supabase.

Consecuencias: evita nueva dependencia/conexión/proveedor; el requisito académico literal «Supabase» se satisface mediante sustitución aprobada de capacidades de almacenamiento, no uso del producto. Si el evaluador exige el proveedor literal, debe aceptar esta diferencia; no es evidencia de aprobación del evaluador. Backups/retención/permisos/ubicación siguen responsabilidad local y revisión pendiente.

Validación: TEST-009 para PostgreSQL real y TEST-008 para bulk; no ejecutados en primera fase.

## ADR-002 — Reutilizar unión Pydantic y preservar ACK del frontend

Estado: **ACCEPTED_FOR_DESIGN**, respuesta explícita del desarrollador en esta sesión: «Conservar frontend/modelos; revisar TEL-STO-002 y TEL-STO-005 para usar TypeAdapter y ACK received (recomendado)».

Contexto: TelemetryEvent es `Annotated[Union[...], Field(discriminator='event_type')]`, no BaseModel con model_validate. TelemetryService comprueba `Object.keys(receipt).length === 1`. Tres campos HTTP generan retries con mismo eventId aun con 200. Prohibiciones de tocar frontend/modelo hacen incompatibles las formulaciones iniciales002/005.

Decisión: adaptar con `TypeAdapter(TelemetryEvent).validate_python(raw)` y nuevo envelope crudo separado. Conservar `{"received":N}` como único ACK HTTP. Servicio retorna received/stored/rejected internos y valida `received=stored+rejected` después del commit; tests comprueban esos conteos y filas reales. No añadir wrapper que se llame TelemetryEvent ni monkey-patch del modelo. No cambios frontend/modelos/JSON/TelemetryReceipt.

Alternativas: modificar modelo/frontend mediante excepción contradice alcance deseado; devolver tres campos sólo a clientes detectados por headers crea contrato nuevo y ambigüedad no solicitada. No elegidas. Revisar dos requisitos académicos explícitamente es la opción autorizada.

Consecuencias: compatibilidad real conservada; no se demuestra cumplimiento literal original de 002/005. ACK recibido no expone número de inválidos al navegador. Lotes inválidos se comprueban internamente y por DB, sin endpoint analítico nuevo. Fallo de DB nunca devuelve200. Tests001–003 y012 deben usar el criterio revisado. Aprobación de ADR no autoriza iniciar implementación del SDD.

## ADR-003 — Reutilizar pool existente; ADK opcional no bloqueante

Estado: **ACCEPTED_FOR_LOCAL_SYNTHETIC_IMPLEMENTATION**, autorizado con el SDD.

Contexto: manifiestos/lock e inspección de aplicación/paquetes/documentación no muestran adk-database ni contrato público/versionado aplicable. SQLAlchemy 2.1.1/asyncpg 0.31.0/Alembic 1.20.0 ya resuelven PostgreSQL/transacciones. No afirmar que ADK no exista fuera de las fuentes inspeccionadas.

Decisión propuesta: repositorio propio mínimo sobre SessionLocal/engine existentes; cero dependencias nuevas. Cualquier futura ADK debe consumirse versionada por contrato público, con adaptador local, sin fuente copiada/modificada, privados ni dependencia circular. Evaluación de ADK opcional separada no detiene trabajo correcto local.

Validación: TEST-008/009 y revisión de imports/manifiestos. No runtime ADK probado.

## ADR-004 — Un servicio para HTTP y sinks internos existentes

Estado: **ACCEPTED_FOR_LOCAL_SYNTHETIC_IMPLEMENTATION**, sinks incluidos en la autorización del SDD.

Contexto: in/out de inventario se capturan tras commit en ServerQueue→stub_sink, no en POST público. Diagnósticos API usan otro sink. El navegador no tiene autoridad para afirmar hechos servidor.

Decisión propuesta: sustituir los tres sinks por adaptadores al mismo servicio/repositorio con allowlists por canal. No nuevas rutas/queues/workers, no cambios de captura/negocio, no bypass de autorización HTTP. Conservar timeout/errores best effort; logging de errores independiente para evitar recursión.

Consecuencia: E2E puede persistir hechos reales sintéticos sin cambiar frontend. No garantiza delivery durable. Cambiar sólo HTTP dejaría TEST-010 incompleto. Validación: TEST-010/015.

## ADR-005 — Proyección mínima, duplicados y retención pendientes

Estado: **ACCEPTED_FOR_SYNTHETIC_IMPLEMENTATION**; revisión de privacidad para uso real pendiente de Claire Whitfield.

Decisión propuesta: allowlists de 39 tipos por evento; service=backoffice, level=info, message=NULL; value sólo timing; eventId/schemaVersion permitidos, requestId sólo interno correlacionable, sin userId/sessionId. Mantener propiedades aprobadas de dominio, sin nuevas identidades. No UNIQUE/UPSERT/dedup: reenvíos cuentan como filas nuevas y el invariante de contadores es simple.

Consecuencias: seudónimos de recurso todavía pueden ser sensibles y no son prueba de anonimato. Se pierde deliberadamente correlación por usuario/sesión; no era necesidad explícita del almacenamiento. La duplicación y pérdida de eventos anteriores al commit siguen posibles. Retención histórica es propuesta no aprobada; cero purgas. Privacidad/jurisdicción/retención deben revisarse antes de activar datos reales; no atribuir revisión a Claire. Validación: TEST-006/014/016 y revisión de entrega.


## Ratificación actual de ADR-001/002/005 — 2026-12-15

El propietario autorizó PostgreSQL explícitamente y respondió «continua» a la recomendación de conservar el ACK received y completar documentación/evidencias. Se registra la ratificación actual de la solución adaptada: TypeAdapter sobre la unión original, ACK público de una clave y contadores internos tras commit, proyección value separada y metadata mínima. No cambia el texto histórico ni los IDs TEL-STO-002/005/008; no se modifica código o contrato.

La evidencia independiente de la aprobación preimplementación del9dediciembre no ha sido recuperada. Esta ratificación no se retrofecha ni se presenta como aprobación formal de4Geeks. El cumplimiento literal de proveedor/método/body permanece diferenciado. Alcance y referencias de sesión: [reconciliación actual](delivery-reconciliation-2026-12-15.md). Publicación/commits/PR no autorizados por esta continuación.


## Sustitución posterior de la adaptación HTTP de ADR-002

El propietario aprobó1(PostgreSQL) y2(TypeAdapter),yposteriormenteautorizó elnuevo incremento de tres contadores. La decisiónTypeAdapter se mantiene; ACKreceived ya noeselcontratopúblicovigente deHTTP. TelemetryStorageReceipt nuevo devuelve received/stored/rejected después delcommit, sin editar TelemetryEvent niTelemetryReceiptinterno. El cliente se adapta explícitamente para aceptar ambosformatos durante transición. Se conserva lahistoria yla falta deactaprevia; no seafirma aprobación académica ni se cambia infraestructura. [Nuevo plan](http-receipt/plan.md).
