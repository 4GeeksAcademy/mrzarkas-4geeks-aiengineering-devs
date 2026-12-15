# Plan mínimo de remediación — no ejecutado

Fecha: 2026-12-15. La autorización actual sólo permite auditoría, rama y estos documentos. No autoriza ejecutar las acciones siguientes, cambiar contratos/código ni modificar PR. Conservar IDs EARS, historial, infraestructura PostgreSQL y trabajo Next posterior.

| ID / prioridad | Requisito y justificación | Archivos / cambios propuestos | Riesgos | Tests / evidencias esperadas | Aprobación necesaria |
| --- | --- | --- | --- | --- | --- |
| R-01 / P0 | Original body3; TEL-STO-005/008; resolver contrato y aceptación de entrega | ADR-002, spec.md, matriz y material PR: ratificación explícita del ACK adaptado y diferencia académica. Código: ninguno si se acepta excepción. Si se exige literal, diseñar cambio concreto antes de tocar router/schemas/cliente/tests | Cambiar sólo respuesta rompe ACK y duplica registros; headers no cumplen body literal | Aprobación versionada; respuesta HTTP real y SQL/logs sin confundir contadores internos. Si hay cambio futuro, tests exactos de ambos contratos y E2E | Propietario para contrato/alcance; evaluador para aceptación académica de desviación. Esta auditoría no inventa esa aprobación |
| R-02 / P1 | Original mapping en telemetry-plan.md; TEL-STO-010/AC-STO-11 | Añadir sección mínima al plan existente y enlaces ADR/mapping; actualizar TEL-T10-01, DOC-001 y matriz, conservando IDs. Sin alterar catálogo/modelos | Duplicación si se copia allowlist completa; evitarlo mediante referencia versionada | Revisión de campos/tipos/metadata/UTC/value, enlaces y coherencia con mapping.py/39tipos; no nuevos tests que dupliquen implementación | Autorización posterior para ejecutar corrección documental |
| R-03 / P1 | Entrega PR título/capturas/lote mixto/no frontend | Preparar propuesta exacta `feat: telemetry event storage`, body que enlace/adjunte capturas PostgreSQL y E2E/SQL real; corregir estado pr-draft sin borrar historia. PR #2: sólo propuesta hasta permiso | JSON ficticio o atribución de DB E2E al runtime habitual; no publicar esas afirmaciones | gh lectura; captura legible ≥5 filas con técnico/negocio; evidencia in/out con origen identificado; HTTP recibido real y M/R logs/SQL diferenciados; diff histórico uis vacío | Permiso posterior para editar docs/PR histórico; aprobación de excepción del JSON si no se cambia contrato |
| R-04 / P1 | ADR-002, TEL-T01-01, integridad preimplementación | Registro de aprobación con versión/autor/fecha/referencia original recuperada. Si no existe, ratificación actual explícita, sin retrofechar ni afirmar reparación de historia | Confundir ratificación actual con aprobación previa/evaluador | Fuente independiente si disponible; indicar UNKNOWN para fecha histórica; enlazar SHA/diff y alcance ratificado | Propietario; acceso read-only a evidencia original si existe |
| R-05 / P1 | TEL-GIT-005/AC-STO-11; atribución correcta | discovery/spec/tasks/matriz/pr-draft: índice breve de fases y estado vigente; preservar revalidation-report histórico y sección original; referenciar esta auditoría | Cambiar silenciosamente aceptación o ocultar límites históricos | Comparaciones separadas Git; cero cambios frontend históricos; ocho rutas posteriores identificadas; enlaces/no contradicciones actuales | Autorización posterior documental; no revertir frontend |
| R-06 / P2 | TEST-012/016, riesgos de retries | Proponer test específico del cliente con received correcto + stored/rejected; opcional experimento de respuesta perdida sólo en entorno desechable aprobado | Tests de red pueden crear eventos/duplicados; no ejecutar contra base habitual | Rechazo ACK extra→retries demostrados; no afirmar exactly-once; pruebas deben añadir cobertura real | Permiso posterior para tests/entorno; ninguna dependencia nueva inferida |

R-01 es bloqueo de conformidad de entrega, no un defecto funcional demostrado del almacenamiento. No hay cambio de código estrictamente necesario probado para cumplir el SDD adaptado. Reimplantar almacenamiento, instalar Supabase, modificar modelos o cambiar frontend automáticamente no son acciones mínimas.

## Contenido mínimo propuesto para telemetry-plan.md

Sección aditiva al final, conservando revisiones históricas:

| Destino | Contrato documentado |
| --- | --- |
| id | UUID generado por PostgreSQL, no eventId ni dedup |
| timestamp | event.timestamp validado con timezone; UTC conserva instante |
| service / event_type | backoffice constante / event.event_type intacto |
| level / message | info / NULL; no severidad ni texto libre en el envelope vigente |
| value | Decimal de frontend_timing_measured.properties.value; NULL en otros tipos |
| tags | Proyección explícita 1.3.0 por evento; dimensiones HealthCore jurisdiction/environment y las específicas del catálogo; sin claves arbitrarias; value separado, metric conservado |
| metadata | eventId y schemaVersion; requestId no-null sólo sink confiable; userId/sessionId se validan pero no persisten |
| procesamiento | EventIngress crudo, TypeAdapter por elemento; rechazo estructural parcial; seguridad request/contexto atómica; una sentencia VALUES y transacción propia; commit antes de confirmar stored; 503 saneado en error |
| respuesta | HTTP actual sólo received; N=M+R interno/logs; explicar desviación del body original y enlazar ADR-002 y evidencia real |

Referencias a mapping-allowlist.md, ADR-001/002/005 y JUnit/E2E, evitando duplicar las 39 allowlists. Añadir criterio documental exacto y evidencia de revisión. No cambiar aquí la política de retención ni presentar seudónimos como datos anónimos.

Secuencia propuesta: resolver R-01/R-04 → corregir documentación R-02/R-05 → preparar material R-03 → validar alcance/entrega → solicitar permiso de publicación concreto. R-06 es opcional y no bloquea el almacenamiento conforme. Ninguna acción ha sido ejecutada por este plan.
