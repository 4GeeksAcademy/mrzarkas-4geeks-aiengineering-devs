# Política propuesta para correcciones de fuentes — decisión pendiente

La política fue ratificada para datos sintéticos mediante la respuesta «Autorizar la política de revisiones explícitas por hash». Está implementada localmente y se está validando. No modifica telemetry_events, Inventory, contratos de captura, hechos originales ni política sintética vigente. La detección/bloqueo y el backfill actual permanecen.

## Propuesta concreta para el prototipo sintético

Cada corrección es una revisión explícita del operador: instancia/país, identidad canónica, hash exacto de la versión anterior, reemplazo validado y digest de evidencia. El evento original permanece inmutable y el linaje enlaza ambas versiones. No hay last-write-wins por fecha,UUIDo recepción. Revisiones contradictorias, cadena incompleta o hash incorrecto producenIncomplete.

Sólo se propone corregir coste de entrada (unit_cost/total_cost coherentes con cantidad original), fechaUTC, clínica dentro del mismo país y departamento del catálogo ya ratificado. Se conserva eventId/tipo/operación/cantidad/moneda/país/identidad de lote y episodio. Se recalculan grupos anterior/nuevo desde la versión explícita y se requiere cobertura/control manual para ambos meses. No se propone anular/borrar eventos, generar reembolsos, cambiar jurisdicción, convertir moneda o introducir datos de pacientes.

Una corrección de fuente aceptada alimentaría una proyección de reporting separada, jamás una escritura al origen. Debe quedar ligada al run/manifest y revalidada al publicar. Un cambio de campos con el mismo hash/identidad sin revisión certificada continúa bloqueado.

## Decisión requerida

Ratificación sintética recibida; la proyección requiere ancla canónica verificada, cobertura original y conteos proyectados explícitos. Rule05 exige no inventar valores/reglas de negocio ausentes; AGENTS protege almacenamiento y contratos. La aprobación se solicita para este perfil sintético, no sustituye la revisión real de Claire ni autoriza clínica/producción. No son las mismas decisiones de calendario/departamentos ratificadas antes.

## Implementación ratificada

Control interno: revisions/revision_policy y projected_expected por clínica. Cada revisión referencia source_run_id canónico, semantic_key, from_hash, evidencia y reemplazo permitido. Anclas con fuente cambiada, instancia ajena, falta de meses/controles o cadena incompatible producenIncomplete. El origen se revalida en un único snapshotRO/RR antes de publicar. Controles sin revisiones conservan su serialización antigua; no se alteran calendarios ni políticaJSONprevia. Las revisiones no son aceptadas por endpoints de captura.
