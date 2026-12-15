# Root Cause Analysis

Fecha: 2026-12-15. No se atribuyen responsabilidades personales. Véanse [auditoría](sdd-compliance-audit.md) y [matriz](requirements-reconciliation.md). Una falta de evidencia de aprobación no demuestra una acción no autorizada.

## RCA-01 — Contrato literal y contrato adaptado

- Síntoma: el ejercicio pide tres claves; HTTP devuelve una. TypeAdapter sustituye el método literal.
- Causa técnica: el cliente exige exactamente una clave; TelemetryEvent es una unión, no una clase con model_validate. Cambiar sólo backend rompe el ACK y genera retries/duplicados.
- Causa metodológica: el SDD adaptó TEL-STO-002/005, pero la aceptación del propietario y la aceptación académica no quedaron separadas en un registro original→decisión→evidencia externa.
- Requisitos: originales de método/contadores; TEL-STO-002/005/008; AC-STO-03/08.
- Detección esperada: discovery y aprobación del SDD. Las contradicciones sí fueron detectadas; el control que falta es la reconciliación formal de aceptación externa, no la validación individual.
- Impacto: implementación técnicamente coherente y no literal; no puede presentarse M/R como body existente.
- Corrección: R-01, determinar contrato de entrega con ratificación/evidencia; conservar implementación mientras se decide.
- Prevención: gate de aceptación por cada desviación, con versión del requisito y quién acepta cada nivel.
- Evidencia: ADR-002, spec histórico/current, telemetry-service.js:51, router.py:115, StorageResult y tests 5/3/2.
- Tipo: SPECIFICATION_INCONSISTENCY y EVIDENCE_GAP; adaptación funcional documentada, no fallo demostrado del código.

## RCA-02 — Mapeo fuera de la ruta exigida

- Síntoma: telemetry-plan.md no contiene el contrato de almacenamiento.
- Causa técnica/documental: la información está en spec.md, mapping-allowlist.md y ADR-005.
- Causa metodológica: TEL-STO-010 sólo exige preservar dimensiones; TEL-T10-01 enumera README/expediente y no la ruta exacta del original. DOC-001 validó esos documentos.
- Requisitos: documentación original; TEL-STO-010 y AC-STO-11, cuya trazabilidad necesita completarse.
- Detección esperada: diseño de tareas y revisión documental de entrega; falló el control de cobertura original→archivo exigido.
- Impacto: evaluador debe buscar otra fuente; value fuera de tags y metadata no quedan explicados en el plan solicitado.
- Corrección: R-02, sección breve enlazada y criterio/tarea explícitos sin renumerar EARS.
- Prevención: checklist documental que exija ruta, contenido y evidencia independiente de tests.
- Evidencia: ausencia de telemetry_events en telemetry-plan.md; D05 y tabla mapping vigentes; cierre T10-01 limitado a otras rutas.
- Tipo: DOCUMENTATION_GAP y fallo de trazabilidad, sin pérdida demostrada de dimensiones en persistencia.

## RCA-03 — Evidencias de publicación incompletas

- Síntoma: PR #2 tiene otro título y su body no incorpora capturas ni JSON de lote mixto.
- Causa técnica: el JSON literal de tres claves no lo produce el endpoint; capturas y resultados existen en archivos separados.
- Causa metodológica: T10-02 pedía preparar borrador y preservar permisos, no verificaba los requisitos académicos concretos de publicación. El borrador histórico quedó con estado anterior al PR.
- Requisitos: título exacto, captura con cinco filas técnicas/negocio y respuesta mixta; AC-STO-11 como enlace pendiente.
- Detección esperada: revisión de descripción del PR y DoD de entrega externa; el control no contrastó material remoto real con el original.
- Impacto: entrega no lista pese a pruebas satisfactorias; no debe simularse JSON ni tratar pr-draft como estado remoto.
- Corrección: R-03 preparar paquete real y propuesta de título/body; modificación del PR sólo tras autorización posterior.
- Prevención: consultar el PR remoto y verificar cada evidencia, distinguida del borrador local.
- Evidencia: gh pr view 2, capturas inspeccionadas, local-activation.json (received7/SQL5/rejected2), JUnit y E2E.
- Tipo: DOCUMENTATION_GAP y EVIDENCE_GAP, no prueba de que no existan eventos reales.

## RCA-04 — Procedencia de aprobación y cronología

- Síntoma: los documentos declaran diseño del 9 de diciembre, pero se incorporan a Git después del código el 14.
- Causa técnica: no hay commit/snapshot previo de spec/ADR en el historial disponible.
- Causa metodológica: aprobación histórica citada retrospectivamente, sin referencia independiente con versión/fecha. No se dispone del prompt completo original del SDD.
- Requisitos: integridad SDD, TEL-GIT-005, TEL-T01-01 y aceptación ADR-002.
- Detección esperada: gate READ/PLAN y antes del cierre de entrega; el control documental aceptó citas internas como suficiente evidencia cronológica.
- Impacto: B=INSUFFICIENT_EVIDENCE; no permite concluir ni implementación iniciada sin permiso ni aprobación verificable previa.
- Corrección: R-04 recuperar referencia original si existe o ratificar hoy sin retroactividad.
- Prevención: snapshot versionado de especificación y registro de aprobación antes de implementación, sin inventar fechas pasadas.
- Evidencia: git log -- spec.md adrs.md; primer commit 42b7344; afirmaciones ADR/discovery y descripción PR.
- Tipo: EVIDENCE_GAP, fallo de trazabilidad. No es evidencia suficiente de fallo de diseño o implementación.

## RCA-05 — Falso positivo de frontend

- Síntoma: revisión anterior atribuyó al ejercicio cambios actuales en uis.
- Causa técnica: comparación del working tree posterior con una base integrada, no baseline 5b7f17b→tip42b7344.
- Causa metodológica: no se separaron entrega histórica, revalidación e incremento Next autorizado.
- Requisitos: cero frontend original; TEL-STO-008/AC-STO-08; preservación TEL-RV-003.
- Detección esperada: INSPECT y auditoría de baselines; falló atribución temporal del diff.
- Impacto: falso incumplimiento y riesgo de proponer reversión innecesaria.
- Corrección realizada sólo en diagnóstico: comparación correcta y clasificación UNRELATED_SUBSEQUENT_CHANGE. R-05 consolida estado documental si se autoriza.
- Prevención: tres referencias explícitas por auditoría (baseline, tip entregado, estado actual); listar cambios sin commit aparte.
- Evidencia: git diff 5b7f17b 42b7344 -- uis vacío; 42b7344 HEAD -- uis vacío; ocho rutas locales del parche15, autorización y NEXT-AC/ACT.
- Tipo: BASELINE_COMPARISON_ERROR y fallo de validación posterior. No se revierte código.

## Límites que no son incumplimientos del alcance aprobado

PostgreSQL es APPROVED_ARCHITECTURAL_DEVIATION. level=info y message=NULL están permitidos; no se exige generar error/login fallido cuando son ejemplos de evento técnico. El rol owner no es INSERT-only, pero TEL-STO-009 exige ausencia de operaciones de aplicación y el límite ya está documentado. Dedup/outbox/retención/privilegios productivos no son funcionalidades obligatorias de este ejercicio. Falta un test específico de ACK con tres claves correctas y una inyección física de respuesta perdida: TEST_COVERAGE_GAP para riesgos, no justificación para reimplementar.
