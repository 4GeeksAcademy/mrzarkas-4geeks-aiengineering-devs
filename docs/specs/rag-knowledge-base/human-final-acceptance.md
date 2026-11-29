# Hito 7 — Aceptación humana final

Fecha de registro: **2026-11-29**, Europe/Madrid.
Revisor: usuario y responsable del proyecto en esta conversación.
Referencia aceptada: `main`, merge `ca3ecab` de `feature/rag-knowledge-base`,
con los ocho commits funcionales conservados y publicado en `origin/main`.

## Decisión recibida

Después de presentar los dos puntos pendientes de cierre del ejercicio, el
usuario instruyó expresamente:

> registra la aceptación humana. El modo oscuro no aplica

Se registra la **aceptación humana final del Hito 7 RAG educativo** para
`RAG-T09-03` y `AC-RAG-09`. La aceptación corresponde al responsable del proyecto;
no se le atribuye el cargo de tech lead de HealthCore ni se inventa una firma
independiente de James Osei, Claire Whitfield u otra persona.

## Alcance aceptado

- Pipeline reutilizable, indexación local aislada, recuperación y generación
  separadas, endpoint autorizado y UI del backoffice integrados en `main`.
- Pruebas y evaluación documentadas: 64 pruebas del pipeline, 759 pruebas API
  distintas, 73 pruebas UI y Recall@3 de 8/8 = 1.00 en el conjunto congelado.
- [Revisión humana de respuestas](human-answer-review.md) aceptada con las
  lagunas de las fuentes sobre Documento A y exactamente 24 horas. Se conservan
  las abstenciones y los cuatro documentos originales.
- **Modo oscuro: NO APLICA**, por decisión expresa del responsable del proyecto.
  El requisito condicional del diseño aprobado contempla los temas existentes;
  el sistema inspeccionado dispone de paleta clara. No queda como desarrollo
  pendiente para este ejercicio ni se afirma que se haya implementado.
- Entrega Git mediante ocho commits, push de la rama y merge directo autorizado
  a `main`. No se creó PR para el RAG; la entrega se realizó por la vía de merge
  solicitada por el usuario y se conserva su historial revisable.

## Resultado y límites

**Aceptación: PASS. F09/G09 cerrado para el ejercicio educativo**, sujeto al
[informe final de validate-delivery](final-delivery-review.md).

Esta decisión no es una aprobación real de Cumplimiento, certificación HIPAA o
UK GDPR, autorización de PHI, piloto, producción ni despliegue. Permanecen las
limitaciones educativas y operativas documentadas en el diseño. No se modifican
modelos, umbral, límites medidos, corpus, permisos ni configuración para registrar
esta aceptación. Los informes anteriores conservan su valor como historial;
su sign-off pendiente queda resuelto por esta decisión posterior.
