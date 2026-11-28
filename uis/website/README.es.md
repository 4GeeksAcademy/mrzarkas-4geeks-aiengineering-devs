## Compose local unificado

`docker-compose.yaml` es la única configuración activa; no requiere override para Next.js. El proyecto por defecto es `healthcore-inventory-validation`, que conserva su volumen de base de datos. Web: http://localhost:3000; backoffice Next.js: http://localhost:3001/next; API: http://localhost:8080/docs. Nginx redirige la raíz del backoffice a Next.js y conserva el legado en `/index.html` y `/management/`. Ambas aplicaciones Next.js usan la API interna `http://backend:8000`. Inventario está disponible en `/next/inventory`.

Los puertos se leen de .env: API_PORT=8080, FRONTEND_PORT=3000, BACKOFFICE_PORT=3001. BACKEND_URL=http://backend:8000 es interno; BACKOFFICE_URL=http://localhost:3001/next es público. Reiniciar desde la raíz del repositorio con:

```sh
podman compose -f docker-compose.yaml up --build -d
```

Para una instancia nueva, proporcionar valores de entorno aprobados; nunca copiar secretos a la documentación. No borrar volúmenes de base de datos.

El volumen existente es `healthcore-inventory-validation_mvp-postgres-data`; su identidad depende del nombre del proyecto y del volumen. Otro `-p` crea un stack y volumen independientes. Verificar el volumen previsto antes de iniciar `db-init`. `BACKOFFICE_URL` debe ser la URL base `/next`, sin sufijo de pantalla. El archivo `.yaml` y la integración Next.js por defecto son excepciones expresamente autorizadas a las instrucciones históricas `.yml`, que se conservan. Validación vigente: [informe](../../docs/specs/monorepo-architecture-restoration/current-validation-report.md).

# Entorno integrado de HealthCore

Un único proyecto Compose comparte API y PostgreSQL entre la página Next.js,
el backoffice de incidencias y Management. Prototipo local con datos sintéticos,
sin datos de pacientes; no autorizado para piloto ni producción.

## Arranque

Desde la raíz del monorepo:

```sh
podman compose up --build -d
```

Con Docker activo, usar `docker compose up --build -d`. El `.env` local ya está
preparado. En una nueva copia, copiar `.env.example` a `.env` y completar las
variables antes del arranque. No subir `.env` a Git.

El arranque aplica migraciones y seeds existentes sobre la base compartida.
Ya no es una base vacía: esta integración prima sobre el alcance mínimo del
ejercicio inicial. No se borran volúmenes ni se importan datos del stack histórico.
El volumen `mvp-postgres-data` conserva su nombre para no reemplazar la base local.

## Aplicaciones

| Aplicación | URL local |
| --- | --- |
| Página Next.js de estado y enlaces | http://localhost:3000 |
| Incidencias operativas | http://localhost:3001/next/incidents |
| Management | http://localhost:3001/next/management/catalogs |
| Estado API y PostgreSQL | http://localhost:8080/status |
| OpenAPI | http://localhost:8080/docs |

Next.js consulta `http://backend:8000/status` en el servidor, sin caché y con
límite de cinco segundos. El backend usa `db:5432`. Incidencias y Management
usan el mismo origen 3001 y los controles de autorización existentes.
Para utilizar sus pantallas, introducir la URL local de la API y un JWT de
desarrollo siguiendo la guía existente de la API.

| Variable | Local value / Valor local |
| --- | --- |
| POSTGRES_DB | healthcore_stack |
| POSTGRES_USER | healthcore_stack |
| POSTGRES_PASSWORD | openssl rand -hex 32 |
| DATABASE_URL | postgresql+asyncpg://USER:PASSWORD@db:5432/DATABASE |
| BACKEND_URL | http://backend:8000 |
| APP_ENVIRONMENT | development |
| JWT_SECRET_KEY | openssl rand -hex 32 |
| API_PORT | 8080 |
| FRONTEND_PORT | 3000 |
| BACKOFFICE_PORT | 3001 |
| BACKOFFICE_URL | http://localhost:3001/next |

Usar en DATABASE_URL los mismos valores de usuario, contraseña y base definidos
arriba. Generar cada secreto por separado. No reutilizar credenciales de otros
entornos. BACKOFFICE_URL es la URL base /next para el navegador; BACKEND_URL es
interna. Compose admite valores de entorno para ambas. Al cambiar el puerto del
backoffice, actualizar BACKOFFICE_URL y revisar CORS para la UI estática: sólo
los puertos de desarrollo 8080 y 3001 se admiten explícitamente.
Node 24 y Python 3.12 se instalan en las imágenes; la primera construcción
requiere Internet. Se mantiene uv para Python y pnpm para Next.js.

## Comprobaciones y parada

```sh
podman compose ps
podman compose logs -f
curl --fail http://localhost:8080/status
curl --fail http://localhost:3000
curl --fail http://localhost:3001
curl --fail http://localhost:3001/next/management/catalogs
podman compose down
```

`db-init` termina correctamente después de preparar la base; los otros cuatro
servicios permanecen activos. `test` solo se ejecuta con su perfil explícito.
No usar `down -v` si se quiere conservar la base. El archivo
`docker-compose.operational-incidents.yml` queda como copia histórica de la
configuración anterior; ya no se necesita para levantar el proyecto.

[English](./README.md).


## Portada HealthCore Digital

La página principal contiene cabecera, hero de bienvenida, tarjetas de
Incidencias operativas y Management, presentación institucional y footer.
Los destinos abren Next.js. Inventario está disponible en `/next/inventory`; la portada conserva sus dos tarjetas existentes. Un indicador discreto en el footer
conserva la consulta existente a /status desde el servidor.

Se utilizan CSS Modules nativos de Next.js (`app/page.module.css`), fuentes
del sistema, foco visible de teclado y soporte de movimiento reducido. El
hero reutiliza `app/assets/imgs/AdobeStock_2207054294.jpeg` con next/image.
El original no se modifica; no hay imágenes ni fuentes externas en ejecución.

Compilar con `podman compose build frontend`. Para ver solo este cambio,
ejecutar `podman compose up -d --no-deps frontend` y abrir el puerto 3000.
No requiere reiniciar backend ni inicializar la base. El paquete ofrece
build/dev/start; no tiene scripts de lint ni pruebas configurados. Revisar
escritorio/móvil, navegación por teclado y ambos enlaces en el navegador.

Validación realizada: build de producción correcto; portada, ambos destinos
y los nueve recursos referenciados responden HTTP 200. Se revisó visualmente
el escritorio. La revisión visual completa en móvil, el recorrido por teclado
y la consola quedan pendientes: los cambios concurrentes de foco de Chrome
impidieron completar esas comprobaciones. No se ejecutaron lint ni tests al
no existir scripts configurados.

## Auditoría de rendimiento

El hero conserva next/image, dimensiones intrínsecas y preload, y añade
`fetchPriority="high"` para su petición LCP. Mediciones reproducibles de
producción y capturas en `../../audit/`; análisis en `../../AUDIT.md`.
`app/icon.svg` proporciona la marca existente mediante los metadatos de Next.js
y evita la petición fallida del favicon predeterminado.
`app/section-heading.js` comparte la estructura eyebrow/h2 de herramientas
y presentación institucional, conservando ids, niveles y CSS Modules.
En esta auditoría se completaron comprobaciones de navegador a 1350/393 px,
salto con teclado, ambos destinos, imagen y excepciones no controladas;
evidencia en `../../audit/steps/05-section-heading/browser-checks.json` y `../../REPORT.md`.

## Cronología interna de incidencias

`/internal/incident-history` es una vista separada, de lectura y desarrollo sintético.
Introducir JWT de desarrollo y UUID; la API existente autoriza ambas lecturas de
historial. `/api/incident-history` reenvía las lecturas en el mismo origen sin
cambiar CORS y responde private/no-store. El token queda en memoria; desconectar
lo elimina y cancela consultas pendientes. No se permiten datos de pacientes.
Timeline y detalle usan next/dynamic tras consultar/seleccionar un evento.
useMemo combina y ordena historiales inmutables; cambiar la selección reutiliza
el cálculo. Portada y backoffice nativo se conservan. Si falla la carga diferida,
se ofrece recargar; hay que introducir el token otra vez.
Build: `podman compose build frontend`. Pruebas desde raíz:
`node scripts/test_caching_frontend.mjs`.
Carga/recuperación en Chrome y reutilización con React Profiler verificadas con fixtures sintéticos; comparativas y límites en ../../docs/CACHING_REPORT.md.
