# Reconciliación de entrega — 2026-12-15

Rama: `audit/telemetry-storage-sdd-compliance`. Baseline del ejercicio: `5b7f17b90b9437cb40fa9ac2a5d1cc8f087952d1`; tip histórico: `42b73444711f6728a19df8a3ef9469aa3df196a6`; HEAD de trabajo: `3208eaaaad5c9708436ba554fe6f1502b9f2992d`.

## Decisión actual y procedencia

El propietario autorizó expresamente PostgreSQL en el adjunto de auditoría. Después de la auditoría, se recomendó conservar `{received}`, documentar su desviación y completar documentación/evidencias antes de publicar. La respuesta posterior **«continua»** autoriza continuar con esa propuesta. Se registra como ratificación actual del contrato adaptado, no como reconstrucción de una aprobación del 9 de diciembre ni aceptación formal del evaluador.

Se conservan TEL-STO-002 (TypeAdapter sobre la unión original), TEL-STO-005 (ACK de una clave y contadores internos tras commit), TEL-STO-008 (compatibilidad del cliente) y ADR-001/002/005. No se añade un nuevo contrato, headers o endpoint. Supabase, model_validate literal y body de tres claves siguen siendo diferencias respecto al original. La proyección de timing.value a su columna se documenta expresamente.

No se ha recuperado evidencia independiente del momento de aprobación histórica de ADR-002. El diagnóstico histórico **INSUFFICIENT_EVIDENCE** se conserva; esta ratificación permite evaluar el alcance vigente desde ahora. No demuestra retroactivamente que todos los gates anteriores se cumplieran.

## Alcance autorizado de esta continuación

Completar mapping en `docs/telemetry/telemetry-plan.md`; añadir trazabilidad documental con IDs existentes; distinguir entrega histórica, revalidación e incremento Next; preparar propuesta concreta de título/body y un paquete de evidencia existente más consultas SQL de solo lectura. No cambiar frontend/backend/modelos/contratos/roles/infra, ejecutar migraciones, enviar nuevos eventos, hacer commit/push ni editar el PR remoto.

| Acción del plan de remediación | Resultado vigente |
| --- | --- |
| R-01 contrato adaptado | Ratificado actualmente por la continuación de la recomendación; aceptación académica pendiente |
| R-02 ruta documental | Sección aditiva en telemetry-plan.md y criterio DOC-001/TEL-T10-01 explícitos |
| R-03 material de entrega | Propuesta local para PR #2 y paquete con fuentes reales; publicación no ejecutada |
| R-04 aprobación histórica | Ratificación actual registrada; procedencia histórica sigue sin acreditarse independientemente |
| R-05 atribución/estados | Secciones actuales añadidas sin sobrescribir informes históricos; frontend histórico intacto y Next posterior separado |
| R-06 cobertura opcional | No ejecutada; no necesaria para esta corrección documental |

## Criterios de esta corrección

- `DOC-001`: telemetry-plan.md contiene la sección PostgreSQL1.3.0 con mapping/metadata/UTC/allowlist/proyección value/validación parcial/bulk/transacción/ACK; enlaces existentes y coherentes con mapping.py.
- `TEL-T10-01` / `AC-STO-11`: evidencia distingue HTTP real, contadores internos y SQL, fases e infraestructura; no cambia aceptación literal silenciosamente.
- `TEL-T10-02`: propuesta exacta `feat: telemetry event storage` con capturas reales, lote mixto, E2E y confirmación frontend del diff histórico; no se declara publicado.
- Preservación: fuentes funcionales, archivos protegidos, JUnit/reportes históricos, capturas y ramas anteriores intactos; sólo documentos autorizados cambian.

## Niveles de cierre

**Literal original: FAIL.** Las diferencias de método/proveedor/body se mantienen visibles y requieren aceptación externa para una entrega con desviaciones. Completar documentos no transforma el ACK en tres claves.

**SDD vigente ratificado: PASS para almacenamiento y corrección documental local**, sujeto a las comprobaciones de enlaces, contenido, fuentes y preservación registradas en el informe final. No extiende ese resultado a aprobación histórica o uso clínico/productivo.

**Material local: preparado para revisión con desviaciones aprobadas por el propietario. Entrega remota: NOT_READY**, hasta autorización de publicación y resolución de aceptación académica. No se edita un PR fusionado por inferencia.

Fuentes: [auditoría histórica](audits/sdd-compliance-audit.md), [plan de remediación histórico](audits/remediation-plan.md), [paquete de evidencia](delivery-evidence-2026-12-15.json), [propuesta PR](pr-update-proposal-2026-12-15.md). Las comprobaciones finales y cualquier límite se registran en [revisión de cierre](delivery-review-2026-12-15.md).

## Autorización posterior para publicación — 2026-12-15

Después de presentar los siguientes pasos concretos — commits de documentación, push y actualización de título/descripción del PR#2 — el propietario respondió «continua». Esta autorización posterior permite publicar esos documentos en la rama de auditoría y actualizar el PR existente, conservando main y los cambios funcionales locales. No se retrofecha la aprobación, se crea un PR nuevo ni se afirma aceptación del evaluador. El estado de preparación descrito arriba corresponde a la fase anterior. [Revisión previa a publicación](publication-review-2026-12-15.md).
