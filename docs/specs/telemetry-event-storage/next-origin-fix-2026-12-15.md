# Corrección del origen de telemetría Next — 2026-12-15

Activación posterior autorizada: eldesarrollador pidió «ejecuta1y2». La imagenya está activa eneldesarrollo habitual yChrome/SQLconfirmaronlanavegación ypersistencia. [Informe deactivación](next-activation-2026-12-15.md),[resultados](next-activation-results-2026-12-15.json). Lasreferencias siguientes aactivaciónpendiente describen laentrega aislada anterior,yquedan superadas por ese incremento autorizado.

Rama `feature/telemetry-event-storage`; HEAD `3208eaaaad5c9708436ba554fe6f1502b9f2992d`. El desarrollador respondió **«autorizo»** a aplicar el [parche concreto](next-origin-proposal-2026-12-15.patch) y validarlo en un entorno aislado. Esta autorización amplía expresamente el alcance anterior que conservaba todo el frontend, sólo para las ocho rutas del parche y su evidencia/QA. No autoriza activar servicios habituales,commits,push oPR.

## Comportamiento resultante

Next anunciaba `http://0.0.0.0:3100/telemetry/events`,origen interno incompatible con el navegador. La configuración ahora devuelve **`/telemetry/events`**,relativo a la raíz. Bootstrap resuelve sólo ese valor exacto contra `window.location.origin` antes de construir el servicio. Así las peticiones de contexto/eventos usan el origen público del navegador ylas rutas existentes del proxy.

Los endpoints absolutos legacy conservan su validación. No se usan headers Host/X-Forwarded-Host para seleccionar destinos ni se admiten rutas relativas arbitrarias. El service mantiene la comparación de origenAPI/receptor,contexto firmado,Bearer,headers,ACKreceived ycontrato1.3.0. No cambian modelos Pydantic,API,pool,DB,reglas de autorización,.env niCompose.

Archivos aplicados: configroute.ts,runtime.js,tests Node/Vitest focalizados yREADMEbilingües de backoffice ysu módulo de telemetría. El parche quedó aplicado tal como se revisó; los archivos generados de Next se construyeron únicamente dentro de un container temporal.

## Validación realmente ejecutada

| Comprobación | Resultado |
| --- | --- |
| Módulo Node existente ycasos relativos | **78 passed,0fail/skip,181.16ms**,Node22.23.4 |
| Vitest de Next actual | **78 passed en10archivos**,8.33s,Node24.21.0 |
| types:check ytypecheck | PASS,exit0,sin regenerar código del repositorio |
| pnpm build | PASS; compilación5.2s ymarkerQA_AND_BUILD_PASS,exit0 |
| Configuración real del build | HTTP200,enabledtrue,endpoint/telemetry/events,environmenttest |
| Chrome Next incidents | Session_started/navigation_viewed HTTP200,ACK2,origen del navegador,headers presentes,0pageerrors |
| SQL independiente Next | Dos eventos exactos persistidos; tags mínimos,sin userId/sessionId/requestId |
| Chrome legacy e inventario | In/outHTTP201/201,legacytécnicoHTTP200/ACK2,seisassetsSHAidénticos |
| SQL independiente legacy/inventario | Dos movimientos,saldo4,inbound/outbound ysession/navigation confirmados |
| Preservación durante QA/build | 0cambios rastreados adicionales;backend/modelos/JSON/migraciones/env/infra yrefs anteriores intactos |
| Limpieza | Cinco containers,red,imagen temporal yrun_dir retirados;containers previos conservados |

Evidencia estructurada: [next-origin-fix-results-2026-12-15.json](next-origin-fix-results-2026-12-15.json). Los78Node y78Vitest son suites distintas; no incluyen ni vuelven a ejecutar las849pruebas backend de la [revalidación previa](revalidation-report-2026-12-15.md),que permanecen como evidencia del núcleo backend sin cambios.

## Entorno aislado y reproducibilidad

Se usó la imagen QA existente `localhost/healthcore-rag-backoffice-test:local` conNode24 ydependencias instaladas. Fuentes actuales se montaron ro en/checkout yse copiaron a/app delcontainer propio. La copia de/public/.next yassets:sync ocurrió sólo allí. El container ejecutó secuencialmente nodeversion,pnpmtest,types:check,typecheck ybuild,con `--network=none`,sin install,pull ni modificar dependencias/lockfiles.

El build se conservó en una imagen temporal nueva para ejecutar exactamente esas fuentes compiladas. No fue un commitGit. La imagen se usó sólo como UI del E2E,en una red QA nueva conAPI yproxy temporales,PostgreSQLtmpfs/puertosloopback yDB telemetry_storage_e2e fresca. La API usó el app existente ro,migraciones/seed existentes yclaves/JWT sintéticos; no se leyó la .env privada ni se consultó la DB habitual.

Los wrappers temporales reutilizaron los adaptersQA del expediente. Sólo sustituyeron la imagenUI preexistente por el build nuevo,su entrypoint/workdir/envdepuerto yregistraron recursos propios; no modificaron fuentes de backend,fixtures,contratos,guards oDDL del repositorio. El harness nuevo abrió Chromeheadless en/next/incidents,conectó un actortecnología sintético yobservó contexto,eventos yACKdelmóduloreal. La consulta SQL filtró por eventIds de esas respuestas. El harnesslegacy existente comprobó inventario ycaptura técnica,con observaciónSQLseparada.

## Aceptación

| ID | Criterio | Evidencia de esta ejecución |
| --- | --- | --- |
| NEXT-AC-01 | Config pública independiente del host interno | Endpointrelativo exacto enunit yHTTPdelbuildactual |
| NEXT-AC-02 | Navegador conecta/envía al origen público | ChromeNextreal,HTTP200,sameOrigintrue ySQLpersistido |
| NEXT-AC-03 | Gates/no-store/campos públicos conservados | Cinco casosVitestconfig yNodecasosrelativos |
| NEXT-AC-04 | Contexto/headers/ACK/modelos conservados | Node78,Chromeheaders/ACK,hashes Pydantic/JSON intactos |
| NEXT-AC-05 | Legacy/inventario compatibles | E2Eexistente201/201/200 ySQLsaldo4 |
| NEXT-AC-06 | Sólo cambios de producto autorizados | Dosarchivosdecomportamiento,tests/docs delparche;protegidosexternos intactos |
| NEXT-AC-07 | Tests/tipos/build/E2E ylimpieza | Resultados yregistro de recursos delJSON;revisión de entrega final |

## Estado y límites

**Aplicado y verificado en código yQAaislado.** AUD-01 queda resuelto para estas fuentes yelbuildprobado. El stack habitual conserva todavía su imagen anterior: activar la nueva imagen allí es una operación distinta que no se ejecutó. Los informes de parámetros/revalidación previos conservan la observación histórica del origen interno yno se presentan como un despliegue posterior.

La corrección no añade deduplicación,outbox,productores,retención ni aprobación para uso real. Datos sintéticos,contexto yautorización existentes permanecen. No hubo commitsGit,push oPR. La evidencia no equivale a certificación HIPAA/UK GDPR niaprobación real deClaire.

## Revisión final de entrega

**PASS para el parche autorizado y su validación sintética aislada.** NEXT-AC-01–07 y los controles de contexto, Rules, autorización, seguridad, arquitectura, pruebas, evidencia y diff fueron verificados con validate-delivery. Las ocho rutas de aplicación coinciden con el parche aprobado; 721 archivos rastreados originales restantes siguen intactos. Enlaces, JSON, hashes, refs, staging vacío y diff-check PASS. Todos los recursos temporales fueron retirados. Activación habitual y operaciones Git quedan fuera de esta entrega.
