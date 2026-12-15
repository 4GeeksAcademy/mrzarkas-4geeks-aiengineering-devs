# Preparación de commits locales

Autorización del propietario: «prepara los commits», después de revisar la separación y validar el incremento. Rama feature/telemetry-http-receipt; base de9457e24120e1fbc091c11383c3aa6526f53063. Se preparan commits locales revisables; push, creación/fusión de PR y cambios de main quedan fuera de esta operación.

## Responsabilidades

1. **Origen Next previo**: ocho rutas del parche de origen público, incluidas sus pruebas y README originales. El índice se prepara con el parche previo; los cuatro README no incluyen aquí sus añadidos del incremento HTTP posterior.
2. **Contrato HTTP y compatibilidad**: modelo/respuesta backend, validación del ACK cliente, pruebas y OpenAPI/tipos. Backend y cliente se conservan juntos porque activar únicamente el body3 contra el cliente antiguo produciría retries.
3. **Documentación y evidencia**: seis README bilingües, SDD/mapping y expediente HTTP con JUnit/E2E/SQL, separación y revisión. Los estados «sin commits» de los informes anteriores describen aquellas fases, no la autorización posterior.

## Validación previa

Contexto, Rules y skill validate-delivery consultados en la revisión precedente. Ninguna fuente protegida ni código cambió desde la validación. Se comprobaron de nuevo rama/baseline/índice, hashes del paquete,849 testcases sin fallos/errores/skips,90Node/78Next/tipos/build y activación HTTP5/3/2 con SQL. Los commits se limitan a las responsabilidades autorizadas y preservan los bytes del working tree mediante snapshot.

El primer commit se reconstruye en el índice a partir del parche Next original y se compara con el baseline preHTTP; se validan sus pruebas Node sobre una copia temporal del contenido del índice. El segundo contiene los archivos funcionales ya validados, sin cambios de BD/modelo de eventos/recibos internos. El tercero reúne la documentación y artefactos íntegros; enlaces/JSON/XML/hashes y diff revisados.

El archivo http-receipt-only.patch es un unified diff archivado: las líneas vacías de contexto llevan su prefijo de espacio. Se conservan sin recortar; para su inspección de whitespace se excluyen únicamente esas líneas de contexto y se comprueba su validez reversible. No se cambia la configuración Git persistente. La comprobación del código/documentos usa git diff --check normal.

**PASS para preparar los commits locales del alcance validado.** Este documento registra el plan y controles, no inventa SHA ni resultado de operaciones aún no ejecutadas. Los SHA finales se obtienen de Git después de crear los commits. El requisito pendiente de entrega remota sigue siendo el nuevo PR contra main, que requiere autorización posterior.

## Resultados comprobados antes del commit documental

Primer commit: 14ae9e7, ocho rutas Next exactas, incluida únicamente la primera ampliación de los README. El primer chequeo de su copia temporal dio77/78porque faltaba docs/telemetry/event-schemas.json en esa copia; se creó el commit antes de cerrar esa comprobación. Se añadió el catálogo a la copia y se verificaron después78/78sin modificar el código o el commit.

Segundo commit: e3e2b99, diez archivos de backend/cliente/contratos/pruebas. Se compararon los blobs del índice con las fuentes ya validadas y se ejecutaron90/90pruebas Node sobre una copia del índice que incluía el catálogo. Las evidencias849backend/78Next/tipos/build/SQL siguen correspondiendo a esas mismas fuentes. El tercer commit documental se prepara después de estos resultados, manteniendo el working tree intacto y sin realizar push.
