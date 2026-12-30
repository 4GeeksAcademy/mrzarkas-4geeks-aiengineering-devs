# Ratificación y autorización del prototipo sintético

El usuario respondió: **«Ratifico lotes distintos y autorizo ambos cambios para el prototipo sintético»**.

Se cierra D2-05 manteniendo `COUNT(DISTINCT lot_id)` por clínica/mes. El count de flags canónicos es equivalente únicamente bajo la invariante de un flag por lote/clínica/mes, además de deduplicación por identidad. Las observaciones incompatibles de un mismo lote siguen rechazándose; no se modifica la fórmula, el briefing original ni los contratos de origen.

G2 queda autorizado para persistencia local regional de la caché Prefect y una nueva tabla `reporting.pipeline_execution_diagnostics` mediante una nueva migración probada sólo en PostgreSQL aislado. Se conserva el esquema mensual de diez columnas y los contratos públicos de Parte3; no se modifica ninguna migración existente.

La implementación de persistencia de claves mediante `cache_policy.key_storage` en Prefect3.9.5 permite conservar el índice de caché sin convertir su servidor efímero en infraestructura compartida. Tanto claves como resultados se guardan fuera del home temporal del runner, por entorno/país e identidad completa de fuente. Es una concreción mínima del almacenamiento autorizado, no un deployment nuevo.

La autorización no abarca datos reales, producción/piloto, revisión real de Claire, cambios de.env/CI/infraestructura compartida, commit/push/PR/merge ni reescritura de telemetría. Memory Bank y Rules siguen fuera de alcance.
