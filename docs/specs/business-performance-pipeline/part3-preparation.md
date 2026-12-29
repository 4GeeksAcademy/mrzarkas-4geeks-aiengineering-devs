# Parte 3 — preparada para implementar subflows

La preparación conserva el reporte mensual de cuatro KPI, una fila clínica-mes,
Decimal exacto, USD/GBP separados y fuentes de sólo lectura. La Parte 2 técnica
local es la baseline; la aceptación docente y el cierre Git se registran aparte.
Este documento prepara el trabajo, no afirma que los subflows estén construidos.

## Contratos que se conservan

| Frontera | Contrato existente | Invariante |
|---|---|---|
| Solicitud | run_id UUID y solicitud durable con país/mes/entorno | HTTP202 no espera ETL; mismo UUID no cambia parámetros |
| Extract | extract_business_events / load_snapshot | SnapshotRef verificado, inputs completos e inmutables; Incomplete no publica |
| Transform | calculate_metrics / transform_business_metrics / load_output | OutputRef versionado/hash; mismo snapshot produce mismos cuatro KPI |
| Load | publish_business_metrics / read_publication | Upsert reemplaza; marker/generación y fencing prueban publicación |
| Operación | inspect_run / pipeline_executions / heartbeat_at | Correlación durable; metadata de Prefect no sustituye el marker |
| Lectura | MonthlyReport y tres rutas normativas más polling | Shape/números/permisos/monedas existentes intactos |

Los diccionarios internos SnapshotRef/OutputRef ya se validan al cargarlos. Los
flows pasan UUID, no payloads ni credenciales. No introducir una segunda fuente
de verdad en resultados de Prefect ni modelos nuevos que alteren estos contratos.

## Secuencia de implementación

1. Registrar los hashes de baseline y ejecutar las pruebas de contratos antes
   de dividir el flow. Reutilizar fixtures de Parte 2 y el caso de doce clínicas.
2. Crear tres subflows internos: extracción, transformación y publicación. Cada
   uno delega a la task/función existente, recibe run_id y devuelve referencias
   pequeñas o conteos. No duplicar cálculos, reservas ni controles de cierre.
3. Mantener business_performance_flow como coordinador. Registrar su identidad
   externa como hasta ahora; los hijos pertenecen al mismo run de negocio. El
   dispatcher, reintentos, cancelación y confirmación de commit se conservan.
4. Adaptar las pruebas de estructura Prefect para recorrer los flows hijos: las
   tres task runs estarán bajo los hijos, no directamente bajo el padre. Mantener
   nombres/funciones y comprobar estados de padre e hijos, replay y fallos.
5. Comparar antes/después filas, Decimal, output_hash, contratos HTTP y generación
   de replay. Probar cancelación de un hijo y recuperación desde PostgreSQL.
6. Preparar el pack mensual usando el GET existente. Una presentación/exportación
   adicional se define después; no construir UI ni introducir librerías en esta
   preparación. Separar compras USD/GBP y mostrar periodo/estado de actualización.

## Criterios de salida de Parte 3

- Tres subflows reales reutilizan los contratos y cálculos existentes.
- Padre/hijos conservan contexto de negocio por UUID y país, sin PHI ni secretos.
- Resultados y contratos antes/después equivalentes; reintento no duplica filas.
- El estado Completed del padre requiere marker válido de PostgreSQL.
- Pruebas Prefect reales, datos tardíos, gap, carrera y cancelación pasan.
- La entrega del pack sólo usa publicaciones completas y no suma USD con GBP.

## Límites

Calendario sintético 2027; no Cloud, deployment compartido, nuevos permisos,
correcciones de fuentes, FX, pacientes ni cambios al reporte de telemetría.
Introducir dependencias, aplicaciones o modificar contratos públicos exige un
alcance específico. Git/PR se realizarán sólo con autorización expresa sobre el
candidato revisado. No hay aprobación clínica ni de producción.

## Implementación posterior

El plan se implementó en el perfil sintético local: tres subflows y pack Markdown,
con equivalencia de contratos/outputs y suite1.028 PASS. Este documento conserva
la preparación inicial. Estado/evidencia vigentes en part3-delivery-review.md.
