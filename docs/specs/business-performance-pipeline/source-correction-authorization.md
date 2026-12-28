# Ratificación de revisiones sintéticas — 2026-12-28

El desarrollador respondió «Autorizar la política de revisiones explícitas por hash» a la pregunta sobre la política preparada en source-correction-proposal.md. La pregunta especificó conservación del hecho original, revisión por hash anterior/evidencia, recálculo de ambos grupos y prohibición de borrar eventos/cambiar país-moneda/generar reembolsos.

Se ratifica ese perfil sintético. Los campos permitidos son coste de entrada coherente con cantidad,fechaUTC,clínica del mismo país y departamento ratificado. Se exige ancla canónica, fuente sin alteración, cobertura original/conteos proyectados y cadena explícita; no last-write-wins. No se atribuye identidad/hora/firma a Claire, no se ratifican datos reales ni cumplimiento clínico. La autorización no concede commits,push,despliegue o acceso a PHI.

La implementación permite cambios declarados y mantiene el origen inmutable. La validación incluye corrección de mes y clínica del mismo país, cadena sucesora por hash y rechazo de cambios no corroborados. No autoriza anulación de hechos ni escritura al origen.
