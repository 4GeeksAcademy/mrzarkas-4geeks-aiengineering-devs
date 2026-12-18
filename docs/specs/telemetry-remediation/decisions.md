> **Estado vigente:** D01 (extensiones), D03 (aviso30d/bandera mensual) y D06 (empty200/ubicación en API central) resueltos por «apruebo, continua». Departamento se limita a los dos ejemplos del briefing. D04/D05 siguen pendientes exclusivamente para calendario/uso real/Parte2. Las propuestas históricas inferiores se conservan como trazabilidad, no son solicitudes repetidas de aprobación.

# Decisiones y ADRs

## ADR-TEL-REM-001 — PostgreSQL como referencia
Estado ACCEPTED: autorización humana expresa §2.7 de la solicitud. Sustituye dependencia obligatoria Supabase para telemetría y futuro pipeline. Mantener ocho columnas y tres índices de EX03; validar PostgreSQL real, no mocks. No acredita aprobación académica ni cumplimiento HIPAA/UK GDPR. Supabase no es bloqueo.

## ADR-TEL-REM-002 — Ledger auxiliar y ACK
Propuesta técnica reversible dentro de remediación autorizada: tabla telemetry_ingestion con clave eventId, hash de proyección canónica, vínculo al registro y received_at UTC de recepción. Índices/restricciones sólo en auxiliar. Un INSERT multirow en telemetry_events por lote; reserva ledger ON CONFLICT y comparación bajo transacción. Orden de claves para evitar deadlocks. Duplicado idéntico cuenta stored como confirmación de persistencia durable, sin nueva fila; conflicto cuenta rejected sin sobrescribir. received=stored+rejected se conserva. Histórico: no borrar filas ni inventar received_at; adoptar registro existente con NULL. Duplicados históricos iguales se agrupan en análisis; contenido histórico conflictivo bloquea esa identidad. Un reinicio pierde caché, conserva idempotencia DB. El hash no sustituye identidad semántica de operaciones.

## ADR-TEL-REM-003 — Reporte técnico conservador
analysis.py en services/central-api/app/telemetry: ubicación normativa vigente de API, equivalente arquitectónico a services/telemetry/analysis.py, sin segundo servicio ni shim. Registrar diferencia de ruta literal como propuesta de aceptación arquitectónica, no autorización académica inventada. Métricas: eventos por día/tipo, tasa de errores por tipo/día derivada de status/outcome, duración media API por día/ruta. SQL filtra rango y tipos; Pandas vectoriza. Reporte general sólo jurisdiction NULL, roles existentes admin/technology, development/test. Acceso regional o producción requiere gobernanza. TTL60, máximo128 ventanas, key UTC/entorno/ámbito; defaults cacheados por solicitud sin fechas. Respuesta period/metrics, errores seguros, ventanas inválidas422. Pandas requerido explícitamente por EX04/solicitud; añadir mediante uv sin Prefect.

## Decisiones humanas pendientes
D01: aprobar extensiones públicas de Inventory (Item category/expiry; Lot expiry; Movement costo histórico Decimal/moneda, departamento y vendor), contratos versionados/aditivos y productores exactos. Recomendación: campos nullable sin backfill, coste obligatorio para nuevas compras después de autorización; no imponer defaults para datos antiguos. AGENTS exige aprobación expresa para contratos públicos y almacenamiento de dominio.
D02: ratificar departamento y catálogo aceptado, granularidad una fila clínica-mes con reconciliación interna.
D03: definir ventana de caducidad y si bandera única lote/clínica/mes; ejemplo30d del briefing no es regla aprobada.
D04: calendario laboral (festivos por región), plazo/hora y reapertura de periodos.
D05: Cumplimiento/Gobierno del Dato para retención, acceso regional y permisos del reporte; sin aprobación ficticia de Claire.
No requieren bloquear dedup ni reporte técnico general con datos sintéticos.

D06: EX03 describe200 para un envelope parseable con arreglo events; el contrato vigente sólo admite1..20 y devuelve422 para vacío. No se cambia silenciosamente el contrato aprobado. Alternativas: conservar restricción con excepción explícita del evaluador, o aprobar extensión aditiva de vacío a200/0/0/0. Recomendación técnica: vacío200 si se exige literalidad. También queda pendiente aceptación de la equivalencia de ruta analysis.py en API central frente a la ruta literal del ejercicio.

## Continuación aprobada por el propietario

El usuario respondió «apruebo, continua» a los pasos/solicitud pendientes. Autoriza extensiones aditivas Inventory, productores canónicos, validación y resolución técnica propuesta del lote vacío. Se adopta la propuesta presentada: aviso30d y bandera única por lote/clínica/mes. No atribuir aprobación real a Claire ni producción. Conservamos catálogo1.3.0 y sus clientes; los eventos de suministros tienen esquema servidor1.4.0 separado, sin modificar TelemetryEvent legado. La ubicación del análisis en API central queda ratificada como decisión del proyecto, no del evaluador académico.

Campos: Item product_category/expiry_date; Lot expiry_date; Movement unit_cost/currency/department/vendor_id más snapshot product_category/expiry_date y total_cost. NULL para legado sin backfill. Coste por unidad base; total=abs(delta)*unit_cost exactoDecimal en entradas, moneda coincide con país y noFX. Departamento se limita a general_consultation/chronic_care, ejemplos explícitos del briefing; no se admiten textos libres ni datos de pacientes. Nuevos clientes pueden completar campos; los requests antiguos siguen válidos y sus eventos incompletos se identifican como tales.

El calendario laboral/festivos, retención y acceso regional real siguen propuestas sin fuente/aprobación específica; no se inventan valores por esta aprobación técnica. Ningún Prefect/ETL/reporting de negocio implementado. La caducidad se evalúa en consultas autorizadas de stock y movimientos, sin scheduler nuevo; ventana0..30d UTC y stock positivo. El stock nunca se modifica directamente. Eventos legacy completed/activated permanecen; no son alias, se añaden hechos canónicos.
