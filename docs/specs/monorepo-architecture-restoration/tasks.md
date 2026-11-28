# Tareas y trazabilidad

- [x] A-00: contexto/rules y Git auditados; manifiesto/referencias generados.
- [x] A-00b: requisitos EARS, diseño, mapa, etapas y rollback propuestos.
- [x] A-01: resolver D01–D04 y completar baseline aislado DB/build/UI; REQ 003/016.
- [x] B-01: mover backend y verificar imports/tests; REQ 001/004/007.
- [x] C-01: mover website y preservar independientes; REQ 002/015.
- [x] D-01: referencias scripts/containers autorizadas; REQ 005/008.
- [x] E-01: docs bilingües y disposición histórica; REQ 009/013.
- [x] F-01: comparación funcional/contratos/seguridad/locks/rollback/referencias; REQ 003/006/010/011/012/014/016.

Ningún checkbox de ejecución se considera satisfecho por generar estos documentos.

## Ejecución autorizada — 2026-11-04

El desarrollador pidió «ejecuta las specs ... para refactorizar nuestra aplicación y setearla como debe», después de recibir mapa y solicitud explícita de aprobación. D01–D04 aceptados para este alcance: reemplazo de excepción Dockerization, traslado byte a byte de protegidos, contexts Compose, .env preservado y recreación .venv; Memory Bank/Rules intactos. No commit/push/PR/despliegue.

B/C/D/E implementadas con verificación de paths/hashes/imports/build/HTTP/scripts. No se marca satisfecho el gate global A/F: suite baseline/post 737 PASS y los mismos dos fallos; revisión desktop/mobile/teclado no ejecutada porque cua.listBrowsers devuelve []. No cierre PASS ni producción. Ver validation-report.md.

## Cierre vigente

PASS: 739 pruebas sin fallos/skips y revisión visual/teclado completada en Chrome nativa. La continuación autorizó corregir dos expectativas antiguas de tests, sin cambiar productores. A/F cerradas; los bloqueos arriba son historia. Ver validation-report.md y visual-review.md.
