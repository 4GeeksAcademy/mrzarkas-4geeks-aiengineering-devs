# Activación de Next en desarrollo — 2026-12-15

Autorización: el desarrollador solicitó **«ejecuta 1 y 2»**: preparar/revisar la actualización de imagen y activarla en el entorno habitual, comprobando navegación, telemetría y persistencia. Rama `feature/telemetry-event-storage`; HEAD `3208eaaaad5c9708436ba554fe6f1502b9f2992d`. Entorno development sintético, proyecto `healthcore-inventory-validation`.

## Resultado

La corrección de origen Next está activa en **http://localhost:3001/next**. Sólo se recreó `backoffice-next`. API, PostgreSQL, Qdrant, web, proxy y db-init conservaron sus IDs, imágenes y montajes. La configuración privada y los archivos de proyecto permanecieron sin cambios durante la operación.

| Comprobación | Evidencia ejecutada |
| --- | --- |
| Imagen candidata | Dockerfile existente, contexto explícito de fuentes, sin red; buildPASS,compilación6.1s |
| Revisión previa | Usuario/workingdir/cmd/puertos iguales a imagen anterior; config200 relativa yruntimeSHAidéntico; probe aislado retirado |
| Dry-run | Sólo backoffice-next se recrea; sin deps/build/pull |
| Activación | Comando seleccionado exit0; Nexthealthy conimagen candidata |
| HTTP | APIhealth/status200,DBconnected; web200,backoffice200 yconfig200 |
| Configuración pública | enabledtrue,endpoint`/telemetry/events`,environmentdevelopment |
| Chrome | Navegación real de incidencias a catálogos; dosreceipts200/ACK2,headers ysameorigin correctos,0pageerrors |
| Persistencia SQL | Cuatro eventos exactos: sesión/navegación para incidents ymanagement; tagsmínimos,ninguna identidad cruda almacenada |
| Negocio | Head0014 yconteos intactos:1incidencia,3artículos,6movimientos,1lote |
| Preservación | API/DB/Qdrant/web/proxy/db-init IDs/imágenes/montajes intactos; .env yfuentes sin cambios |
| Recuperación | Imagen anterior retenida bajo etiqueta propia de recuperación |
| Limpieza privada | Probe yrun_dir retirados tras exportar evidencia saneada;sincredenciales retenidas |

Evidencia estructurada: [next-activation-results-2026-12-15.json](next-activation-results-2026-12-15.json). Las pruebas78Node/78Next/tipos/ChromeSQL del [incremento aislado](next-origin-fix-2026-12-15.md) siguen siendo evidencia previa; aquí se verificó además el artefacto runtime y el entorno habitual. No se volvió a ejecutar una suite que escribiera datos de negocio compartidos.

## Preparación y revisión antes de activar

Se registraron los IDs, imágenes, volúmenes, parámetros públicos yconteos de negocio del entorno habitual. APP_ENVIRONMENT=development yhead0014 estaban confirmados. Se construyó `localhost/healthcore-next-activation-x814yyz` con el Dockerfile original de backoffice, mediante un contexto temporal que contenía sólo fuentes/config/lockfile previstos, sin .env ni secretos.

El build usó `--pull=never --network=none --target runtime`,límites CPU/memoria compatibles conPodman ydependencias existentes. El primer intento rechazó `--cpus`; se sustituyó sólo ese parámetro por CPUperiod/quota yelbuild pasó. No hubo activación antes de terminar yrevisar la candidata. El runtime mantuvo el usuario node,workingdir/cmd/puertos originales.

Un container de revisión sinred comprobó configGET yhash delruntime servido; fue retirado. Se preservó la imagen antigua como `localhost/healthcore-next-recovery-x814yyz` yse asignó la candidata a la etiqueta canónica del servicio. El dry-run confirmó el único servicio afectado. No se editaron Compose,.env,Dockerfile,infraestructura de archivos niaplicaciones.

## Activación y resolución del proxy

Desde la raíz se ejecutó:

```sh
podman compose -f docker-compose.yaml up -d --no-deps --no-build --pull never --force-recreate backoffice-next
```

Next cambió deIPinterna10.89.22.5 a10.89.22.10 yquedó healthy. Nginx conservaba la dirección anterior yrespondió502 transitorio. Tras `nginx -t` exitoso se ejecutó `nginx -s reload` en el proxy existente. Esa recarga resolvióDNS sin recrear el proxy ni cambiar imagen/configuración; después todas las URLs verificadas devolvieron200. No se ejecutaron migraciones,seeds oarranque de dependencias.

Imagen actual: `b610dc49a2a3967ce9de0f3be4886a72189cb8ef8c0c61a09ab7c7fad2bd0083`. Nextactual: `fbbae9d00fb549b44cf97a4426f892b640004a464e6233b3dc95b4ba20e2bdd9`. Los otrosservicios conservaron susidentidades originales,descritas enJSON.

## Verificación real del entorno habitual

Chromeheadless abrió `/next/incidents`,conectó un actor tecnología sintético conJWTde desarrollo existente y navegó por el enlace de catálogos a `/next/management/catalogs`. Se observaron dos lotesHTTP200 conACK2,headers Bearer/contexto presentes ydestino delmismo origen público. No se publicaron credenciales,pseudónimos,contenido de incidencias ni trazas/HAR/capturas. No se crearon ni editaron registros de negocio.

La conexión SQL independiente filtró exactamente los cuatroeventIds de las respuestas yconfirmó los event_types,views `incident_queue`/`management`,environmentdevelopment,jurisdictionnull yallowlists de tags. userId/sessionId/requestId no aparecen en tags. Se compararon los conteos de negocio,head ymontajes con elregistro previo. La única escritura de validación fue telemetría técnica sintética esperada; no se ejecutó fullpytest contra esta base.

## Aceptación y recuperación

| ID | Criterio | Resultado |
| --- | --- | --- |
| ACT-01 | Candidata concreta revisada antes de activar | PASS,build/review/probe/dry-run |
| ACT-02 | Sólo Nextrecreado,config/API/DBconservadas | PASS,IDs/imágenes/montajes yhash deenv |
| ACT-03 | Navegación yenvío correctos enentornohabitual | PASS,Chrome2vistas/2receipts200 |
| ACT-04 | Persistencia exacta ydatos de negocio intactos | PASS,SQL4eventos yconteos iguales |
| ACT-05 | Disponibilidad yrecuperación preparada | PASS,healthy/HTTP200 ytaganterior retenido |
| ACT-06 | Evidencia saneada ysinoperacionesGit | PASS,JSON/diff/ref ycredencialesnoexportadas |

La etiqueta de recuperación conserva la imagen anterior; no se utilizó rollback porque la actualización pasó. La imagen candidata activa yla de recuperación se retienen como artefactos operativos. El contenedor de probe ylos archivos temporales privados se retiran tras exportar evidencia; no se eliminan imágenes activas ni volúmenes.

La activación resuelve AUD-01 en el desarrollo habitual. No autoriza producción,datos reales,revisión deClaire,retención otransferencias sanitarias. No se realizaron commitsGit,push niPR.

## Revisión final de entrega

**PASS: pasos1y2 completados en desarrollo sintético.** ACT-01–06 y los controles de contexto, Rules, autorización, arquitectura, seguridad, validaciones, evidencia y diff se revisaron con validate-delivery. La candidata se revisó antes de activar; sólo Next se recreó; proxy/config/API/DB y negocio conservados; HTTP/Chrome/SQL y cleanup privado verificados. Imagen activa y recovery disponibles. No quedan tareas del alcance aprobado ni operaciones Git autorizadas pendientes.
