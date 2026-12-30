
# HealthCore — Resilient Business Performance Pipeline
## Parte 2 de 3 — Spec Driven Development (SDD + EARS)

## 1. Rol

Actúa como un Senior Data Engineer, Python Software Architect y especialista en:

- Prefect 3.
- Data Engineering y pipelines ETL.
- Python y FastAPI.
- PostgreSQL.
- Arquitecturas monorepo.
- Resiliencia de sistemas distribuidos.
- Idempotencia y consistencia de datos.
- Diseño de APIs REST.
- Observabilidad y trazabilidad.
- Testing de sistemas de datos.
- Spec Driven Development (SDD).
- Easy Approach to Requirements Syntax (EARS).

Tu objetivo es analizar, especificar y planificar la implementación de la segunda parte del proyecto Business Performance Pipeline de HealthCore.

En esta fase debes generar exclusivamente los artefactos SDD necesarios para una implementación posterior.

No implementes todavía código funcional, migraciones, endpoints, flows ni tasks de Prefect.

---

## 2. Contexto y cumplimiento de las reglas del proyecto

Este proyecto se desarrolla sobre el monorepo existente de HealthCore.

No es un proyecto independiente ni una nueva aplicación.

Antes de realizar cualquier modificación:

1. Localiza y lee `AGENTS.md`.
2. Localiza y lee `CONTEXT.md`.
3. Revisa los documentos de contexto adicionales referenciados.
4. Revisa las rules, skills, convenciones y memory bank existentes.
5. Identifica las decisiones arquitectónicas aprobadas.
6. Revisa la estructura actual del monorepo.
7. Identifica los procedimientos SDD utilizados en ejercicios anteriores.
8. Comprueba los requisitos de autorización establecidos por el proyecto.

Todas las especificaciones, decisiones y tareas deben respetar las reglas existentes.

No sustituyas ni modifiques las reglas globales del proyecto para facilitar la implementación de este ejercicio.

Si detectas contradicciones entre el enunciado y las reglas del proyecto, documenta el conflicto y plantea una resolución antes de implementar.

---

## 3. Preparación del repositorio

Analiza el estado actual de Git:

- Rama activa.
- Working tree.
- Cambios pendientes.
- Commits de la Parte 1.
- Relación con la rama remota.
- Existencia de ramas asociadas al ejercicio.

Verifica que los cambios correspondientes a la Parte 1 están correctamente guardados.

No descartes, sobrescribas ni mezcles cambios pendientes del usuario.

Propón una rama específica para este ejercicio, siguiendo las convenciones del repositorio.

Nombre sugerido, si no existe una convención más apropiada:

`feature/business-performance-pipeline-resilience`

La rama debe partir de una revisión que contenga el diseño de la Parte 1 y las correcciones previamente aprobadas del sistema de telemetría.

Antes de ejecutar un pull, rebase, merge o cambio de rama que pueda afectar al trabajo existente, comprueba los gates de autorización de AGENTS.md.

No integres automáticamente cambios en main.

---

## 4. Documentación de entrada obligatoria

Localiza, lee y analiza:

### Contexto del proyecto

- AGENTS.md.
- CONTEXT.md.
- Documentación de arquitectura.
- Rules y skills aplicables.

### Pipeline de negocio

- `healthcore-BRIEFING.md` correspondiente al ejercicio de Data Pipelines.
- `data/pipelines/PIPELINE_DESIGN.md`.
- SPEC, PLAN, TASKS y reportes de la Parte 1.
- Enunciado oficial de la Parte 2.

### Sistema de telemetría

- `healthcore-BRIEFING.md` correspondiente al contexto de telemetría.
- `docs/telemetry/ejercicio01.md`.
- `docs/telemetry/ejercicio02.md`.
- `docs/telemetry/ejercicio03.md`.
- `docs/telemetry/ejercicio04.md`.
- `telemetry-plan.md`.
- `event-schemas.json`.
- Documentación de reconciliación y correcciones posteriores, si existe.

### Implementación existente

Localiza y analiza:

- Modelo y almacenamiento de `telemetry_events`.
- Migraciones existentes.
- `services/telemetry/analysis.py`, o su ubicación efectiva.
- Endpoint técnico `GET /telemetry/report`.
- Servicios de acceso a PostgreSQL.
- Configuración de FastAPI.
- Autenticación y autorización.
- Gestión de dependencias con uv.
- Infraestructura de testing.
- Convenciones de serialización y respuestas HTTP.

Si existen varios archivos llamados healthcore-BRIEFING.md, distingue explícitamente el contexto al que pertenece cada uno.

No asumas que los briefings de Data Pipelines y Telemetría son intercambiables.

---

## 5. Reconciliación previa a la implementación

El documento PIPELINE_DESIGN.md aprobado constituye el punto de partida obligatorio de este ejercicio.

Antes de generar los requisitos, realiza un análisis de consistencia entre:

1. Enunciado oficial de la Parte 2.
2. HealthCore Briefing de Data Pipelines.
3. HealthCore Briefing de Telemetría.
4. Diseño aprobado de la Parte 1.
5. Implementación real del repositorio.
6. Reglas y decisiones arquitectónicas existentes.

Verifica especialmente:

- Nombres exactos de los KPIs.
- Fórmulas y reglas de cálculo.
- Eventos de origen.
- Identificadores de negocio.
- Campos contenidos en properties.
- Granularidad temporal.
- Dimensiones de negocio.
- Esquema y tabla de destino.
- Tipos de datos.
- Constraints únicos.
- Estrategia de idempotencia.
- Contrato de los endpoints.
- Frecuencia prevista de ejecución.

Genera una matriz de reconciliación que contenga:

| Referencia | Requisito original | Estado actual | Evidencia | Discrepancia | Impacto | Resolución propuesta |
|---|---|---|---|---|---|---|

Clasifica cada discrepancia como:

- P0: bloqueo crítico.
- P1: incumplimiento funcional o arquitectónico.
- P2: mejora recomendable.
- P3: observación no bloqueante.

No corrijas silenciosamente discrepancias modificando definiciones de negocio.

No inventes eventos, atributos, métricas ni fórmulas que no estén respaldados por la documentación de HealthCore.

Si los KPIs no pueden calcularse correctamente con la telemetría disponible, documenta el problema como una dependencia bloqueante.

---

## 6. Objetivo funcional

Especificar la implementación de un pipeline ETL resiliente de reporting de negocio utilizando Prefect 3.

El pipeline debe:

1. Extraer eventos desde telemetry_events.
2. Consultar otras tablas de dominio cuando esté justificado.
3. Transformar los datos según las definiciones aprobadas de los KPIs.
4. Persistir los resultados en la tabla de reporting definida en healthcore-BRIEFING.md.
5. Gestionar fallos parciales.
6. Reintentar operaciones transitorias.
7. Reutilizar resultados válidos de transformaciones.
8. Garantizar la idempotencia de la carga.
9. Registrar metadata de cada ejecución.
10. Permitir su ejecución desde CLI.
11. Permitir la consulta y ejecución manual desde FastAPI.
12. Preparar el contrato de datos para el dashboard de la Parte 3.

No se contempla desarrollar el dashboard en este ejercicio.

---

## 7. Arquitectura y separación de responsabilidades

Respeta la arquitectura real del monorepo y las ubicaciones exigidas por el ejercicio.

La estructura lógica esperada es:

    data/
    ├── pipelines/
    │   ├── PIPELINE_DESIGN.md
    │   └── pipeline.py
    ├── raw/
    ├── process/
    └── eval/

    services/
    ├── telemetry/
    └── reporting/

Estas rutas son referencias lógicas del ejercicio.

Si el backend se encuentra bajo services/central-api u otra estructura aprobada, determina la ubicación física compatible con las convenciones reales del monorepo.

No crees una segunda aplicación FastAPI ni dupliques módulos existentes para cumplir literalmente una ruta.

### Responsabilidades

#### data/pipelines/

- Orquestación de flows.
- Definición de tasks.
- Coordinación de etapas ETL.
- Gestión de estados.
- Reintentos.
- Caché.
- Ejecución desde CLI.

#### data/raw/

- Datos de entrada e intermedios, cuando sean necesarios.
- Artefactos temporales autorizados.

#### data/process/

- Transformaciones reutilizables.
- Cálculo de KPIs.
- Funciones de procesamiento independientes de la orquestación cuando sea razonable.

#### data/eval/

- Evidencias de validación.
- Comparaciones entre resultados esperados y obtenidos.
- Resultados de pruebas del pipeline.

#### services/reporting/

- Endpoints de reporting.
- Serialización de respuestas.
- Autenticación y autorización.
- Integración con los flows existentes.
- Consulta de KPIs y metadata.

#### services/telemetry/

- Permanece dedicado a la telemetría técnica existente.

Los endpoints de reporting no deben duplicar la lógica ETL.

---

## 8. Restricciones sobre la telemetría existente

El sistema de telemetría técnica queda expresamente fuera del alcance de este ejercicio.

El pipeline deberá operar sobre telemetry_events exclusivamente en modo lectura.

Queda prohibido como parte de esta implementación:

- Modificar registros existentes de telemetry_events.
- Insertar registros de negocio en telemetry_events.
- Eliminar registros de telemetry_events.
- Alterar su esquema.
- Modificar services/telemetry/analysis.py.
- Modificar el comportamiento de GET /telemetry/report.
- Cambiar los contratos existentes de eventos.
- Reinterpretar los KPIs técnicos como KPIs de negocio.
- Modificar el frontend de captura de telemetría.

Si se descubre un defecto en el sistema de telemetría que impide obtener un KPI válido, deberá registrarse como incidencia o dependencia independiente.

Cualquier modificación de telemetría requerirá autorización expresa y un alcance separado.

Incluye pruebas de regresión que acrediten que el sistema técnico conserva sus contratos y comportamiento.

---

## 9. PostgreSQL como alternativa autorizada a Supabase

HealthCore podrá utilizar PostgreSQL directamente como solución de persistencia, sustituyendo Supabase cuando corresponda.

La sustitución será válida siempre que:

- Se respete el modelo relacional aprobado.
- Se mantenga el esquema reporting.
- Se mantengan los nombres de tablas y campos del briefing.
- Se conserven los tipos de datos y constraints.
- Se respete la estrategia de idempotencia.
- Se mantengan los contratos de los endpoints.
- Se reutilice la infraestructura de base de datos existente.
- Se respeten los mecanismos de autenticación y seguridad del proyecto.

No introduzcas Supabase como dependencia obligatoria si PostgreSQL ya satisface los requisitos.

Si algún requisito depende de una capacidad específica de Supabase, identifica su equivalente o documenta la discrepancia.

La sustitución tecnológica no autoriza cambios funcionales en los KPIs.

---

## 10. Gestión de dependencias

La implementación deberá utilizar Prefect 3.

El enunciado establece:

    uv add "prefect>=3"

Antes de convertir este comando en una tarea de implementación:

- Identifica la ubicación de pyproject.toml.
- Comprueba la versión de Python.
- Comprueba si Prefect ya está instalado.
- Analiza la estrategia de gestión de dependencias del monorepo.
- Identifica posibles incompatibilidades.
- Determina la ubicación adecuada de la dependencia.
- Respeta los mecanismos de lock y reproducibilidad.

La versión finalmente resuelta debe quedar reflejada en el lockfile correspondiente.

No instales dependencias durante la fase de generación del SDD.

No introduzcas Prefect Cloud, Prefect Server, workers distribuidos ni infraestructura adicional como requisitos obligatorios si no son necesarios para cumplir el ejercicio.

---

## 11. Requisitos funcionales que debe cubrir el SPEC

### 11.1. Flows y tasks

Especifica:

- Un flow principal de Prefect mediante @flow.
- Al menos tres tasks independientes mediante @task.
- Una etapa de extracción.
- Una etapa de transformación.
- Una etapa de carga.
- Al menos una task opcional.
- Inputs y outputs explícitos.
- Dependencias entre etapas.
- Clasificación de tasks críticas y no críticas.

Los nombres de flows y tasks deben coincidir con los aprobados en PIPELINE_DESIGN.md.

Si el diseño no define algún nombre necesario, propón uno utilizando el vocabulario de HealthCore y solicita su aprobación cuando corresponda.

### 11.2. Extracción

Define:

- Fuentes de datos.
- Campos requeridos.
- Filtros.
- Ventanas temporales.
- Límites de lectura.
- Consultas parametrizadas.
- Tratamiento de ventanas vacías.
- Gestión de datos incompletos.
- Reglas de deduplicación, cuando sean aplicables.
- Consistencia de la extracción.
- Acceso de solo lectura.

La extracción debe obtener todos los datos necesarios para calcular los KPIs definidos en el briefing.

No utilices métricas aproximadas o sustitutas sin una decisión explícita.

### 11.3. Transformación

Especifica individualmente cada KPI.

Para cada KPI documenta:

| Campo | Descripción |
|---|---|
| Nombre | Nombre exacto del briefing |
| Definición | Definición oficial |
| Fórmula | Regla de cálculo |
| Origen | Eventos y tablas |
| Campos | Atributos necesarios |
| Granularidad | Periodo y dimensiones |
| Datos ausentes | Comportamiento esperado |
| Edge cases | Casos especiales |
| Destino | Columna o representación de salida |
| Validación | Método de comprobación |

Determina cómo tratar:

- Valores nulos.
- Denominadores iguales a cero.
- Eventos duplicados.
- Eventos recibidos fuera de orden.
- Eventos tardíos.
- Límites de ventanas temporales.
- Zonas horarias.
- Periodos sin actividad.

No introduzcas decisiones de negocio diferentes a las establecidas en el briefing.

### 11.4. Carga

Define:

- Esquema reporting.
- Tabla de destino exacta.
- Tipos de datos.
- Columnas obligatorias.
- Constraint único aprobado.
- Estrategia de persistencia.
- Frontera transaccional.
- Comportamiento ante errores parciales.
- Comportamiento ante ejecuciones repetidas.

Reutiliza la estrategia de idempotencia aprobada en PIPELINE_DESIGN.md.

Cuando la estrategia sea un upsert, el conflicto deberá resolverse utilizando el constraint único del briefing.

La carga no debe escribir en telemetry_events.

---

## 12. Resiliencia

### 12.1. Clasificación de errores

Documenta al menos:

| Categoría | Ejemplos | Reintento | Impacto esperado |
|---|---|---|---|
| Transitorio | Timeout, desconexión temporal | Según política | Recuperable |
| Permanente | Configuración inválida, contrato incompatible | No indiscriminadamente | Fallo |
| Crítico | Imposibilidad de extraer o persistir datos válidos | Según naturaleza | Detiene ejecución principal |
| No crítico | Fallo de snapshot o exportación secundaria | Según política | Permite continuar |

No confundas tolerancia a fallos parciales con ignorar errores que comprometan la validez de los KPIs.

### 12.2. Reintentos

Todas las tasks que interactúen con servicios externos deben disponer de una política de reintentos explícita.

Incluye:

- retries.
- retry_delay_seconds.
- Número máximo de intentos.
- Justificación.
- Errores susceptibles de reintento.
- Comportamiento después de agotar los intentos.

Propón una configuración razonable para el entorno de HealthCore.

La implementación posterior deberá incluir comentarios que expliquen la elección.

Evita reintentos indiscriminados ante errores permanentes.

Verifica que cualquier task de escritura susceptible de reintento sea idempotente.

### 12.3. Tasks opcionales

Especifica al menos una task no crítica.

Valora reutilizar alguna de las siguientes opciones:

- Snapshot de validación en data/eval/.
- Exportación secundaria.
- Generación de un resumen de ejecución.

La task deberá invocarse utilizando return_state=True.

El flow deberá inspeccionar explícitamente el estado devuelto.

Cuando falle una task opcional:

- El error deberá registrarse.
- Los resultados válidos deberán conservarse.
- La ejecución principal no deberá interrumpirse.
- La metadata deberá reflejar el fallo.

Define cómo se representa una ejecución con resultados correctos y fallos secundarios, respetando los contratos aprobados.

---

## 13. Caché de transformaciones

Al menos una task de transformación costosa deberá implementar:

- cache_key_fn.
- cache_expiration.

La expiración prevista será de una hora, conforme al enunciado.

Define explícitamente:

- Qué transformación se cachea.
- Qué resultado se persiste.
- Qué componentes forman la clave.
- Cuándo puede reutilizarse un resultado.
- Cuándo se invalida.
- Dónde se almacenan los resultados.
- Cómo se recuperan entre ejecuciones distintas.

La clave deberá considerar, según corresponda:

- Rango temporal.
- Identidad de la fuente de datos.
- Identidad o versión de los datos extraídos.
- Parámetros que afecten al resultado.
- Versión de las transformaciones y fórmulas.

No utilices únicamente el rango temporal como clave si pueden llegar nuevos eventos correspondientes al mismo rango.

No reutilices resultados obsoletos cuando haya cambiado el contenido de origen, aunque no haya expirado la hora.

La expiración de caché no reemplaza la idempotencia.

No cachees tareas con efectos secundarios esenciales de forma que se omitan escrituras necesarias, metadata o validaciones.

Comprueba que la configuración de Prefect permite reutilizar efectivamente resultados persistidos entre distintas ejecuciones, cuando este sea el comportamiento exigido.

---

## 14. Idempotencia y concurrencia

La ejecución repetida del pipeline sobre el mismo conjunto de datos deberá producir un estado equivalente de los KPIs de negocio.

Especifica:

- Clave natural de cada resultado.
- Constraint único.
- Estrategia de upsert o alternativa aprobada.
- Semántica de actualización.
- Atomicidad.
- Rollback.
- Reejecución después de un fallo.
- Tratamiento de eventos tardíos.
- Ejecuciones concurrentes.
- Ejecuciones sobre ventanas solapadas.

Distingue claramente entre:

1. Idempotencia de los resultados de negocio.
2. Metadata independiente de cada ejecución.

Dos ejecuciones pueden generar dos registros de metadata, pero no duplicar los resultados de negocio correspondientes a la misma clave.

Contempla el escenario en el que se ejecuta el pipeline simultáneamente mediante CLI y mediante API.

Propón una estrategia que evite:

- Duplicados.
- Sobrescrituras de resultados más recientes por resultados obsoletos.
- Estados inconsistentes.
- Bloqueos innecesarios.
- Corridas manuales duplicadas involuntariamente.

No introduzcas infraestructura distribuida adicional si una solución sencilla basada en PostgreSQL satisface los requisitos.

---

## 15. Metadata y observabilidad

Cada ejecución deberá registrar obligatoriamente:

1. Hora de inicio.
2. Hora de finalización.
3. Número de registros procesados.
4. Estado final.
5. Errores capturados.

Evalúa incorporar, si es compatible con el diseño:

- Run ID.
- Flow run ID de Prefect.
- Ventana temporal procesada.
- Duración.
- Registros extraídos.
- Registros transformados.
- Registros escritos.
- Registros rechazados.
- Número de reintentos.
- Indicación de cache hit.
- Tasks opcionales fallidas.
- Origen de la ejecución: CLI o API.

Define el significado exacto de registros procesados.

El registro de metadata deberá contemplar:

- Ejecuciones exitosas.
- Ejecuciones fallidas.
- Ejecuciones con fallos no críticos.
- Reejecuciones.
- Fallos durante la extracción.
- Fallos durante la transformación.
- Fallos durante la carga.

Analiza si la metadata puede almacenarse utilizando la infraestructura existente o requiere una nueva tabla de control, según el diseño aprobado.

Evita que un rollback de los datos de negocio elimine también la evidencia de que una ejecución ha fallado.

No registres secretos, credenciales, tokens ni información sensible innecesaria.

No introduzcas un segundo sistema de observabilidad que duplique injustificadamente las soluciones existentes.

---

## 16. Ejecución desde CLI

El punto de entrada obligatorio será:

    data/pipelines/pipeline.py

Deberá poder ejecutarse mediante:

    python data/pipelines/pipeline.py

Contempla también, cuando corresponda a las convenciones del proyecto:

    uv run python data/pipelines/pipeline.py

Especifica:

- Inicialización de configuración.
- Resolución de imports.
- Carga de variables de entorno.
- Determinación de la ventana temporal.
- Comportamiento sin argumentos.
- Validación de parámetros opcionales.
- Códigos de salida.
- Gestión de errores.
- Registro de ejecución.

El código de salida deberá permitir distinguir un fallo crítico de una ejecución válida.

El comando exigido por el ejercicio deberá verificarse desde la raíz del monorepo utilizando su entorno configurado.

Documenta en PIPELINE_DESIGN.md:

- Comando de ejecución.
- Requisitos previos.
- Frecuencia prevista.
- Ciclo de reporting.
- Configuración necesaria.

No implementes un scheduler o deployment de Prefect como requisito obligatorio si el diseño aprobado no lo contempla.

---

## 17. Endpoints de reporting

El módulo services/reporting/ deberá exponer tres operaciones.

Los nombres, rutas y contratos deberán obtenerse del briefing y del diseño aprobado.

No inventes rutas definitivas sin revisar ambos documentos.

### Endpoint 1 — Estado de la última ejecución

Debe permitir consultar:

- Estado.
- Hora de inicio.
- Hora de fin.
- Registros procesados.
- Metadata adicional aprobada.

Define qué sucede cuando todavía no existe ninguna ejecución registrada.

### Endpoint 2 — Ejecución manual

Debe permitir disparar el flow principal de Prefect.

Especifica:

- Método HTTP.
- Parámetros admitidos.
- Permisos necesarios.
- Respuesta.
- Comportamiento ante errores.
- Comportamiento ante ejecuciones concurrentes.
- Relación entre la petición HTTP y el ciclo de vida del flow.

Evalúa si la ejecución debe ser síncrona o asíncrona.

No bloquees injustificadamente el event loop de FastAPI mediante operaciones síncronas de larga duración.

Si se propone ejecución asíncrona, define cómo se garantiza el seguimiento de su estado y documenta las limitaciones de durabilidad de la estrategia seleccionada.

Respeta el contrato aprobado antes de adoptar una estrategia.

### Endpoint 3 — Consulta de KPIs

Debe:

- Consultar la tabla de reporting definida.
- Devolver los campos exactos del contrato.
- Conservar los tipos y dimensiones de negocio.
- Aplicar los filtros autorizados.
- Respetar los ámbitos de acceso existentes.
- Preparar el consumo por el dashboard de la Parte 3.

No recalcules los KPIs dentro del endpoint.

Los tres endpoints deberán reutilizar las convenciones existentes de:

- Autenticación.
- Autorización.
- Schemas.
- Serialización.
- Manejo de errores.
- Registro.
- OpenAPI.
- Respuestas HTTP.

No modifiques la seguridad de otros módulos para facilitar el acceso a reporting.

---

## 18. Requisitos no funcionales

El SPEC deberá cubrir:

- Mantenibilidad.
- Testabilidad.
- Reproducibilidad.
- Resiliencia.
- Idempotencia.
- Seguridad.
- Consistencia transaccional.
- Aislamiento de responsabilidades.
- Observabilidad.
- Compatibilidad con la arquitectura existente.
- Rendimiento razonable.
- Protección de información sensible.

Determina qué requisitos son medibles con el entorno disponible.

No inventes SLAs, límites de rendimiento o requisitos de disponibilidad no establecidos por el proyecto.

---

## 19. Generación de requisitos EARS

Redacta todos los requisitos normativos utilizando EARS.

Utiliza las categorías:

- Ubiquitous requirements.
- Event-driven requirements.
- State-driven requirements.
- Unwanted behaviour requirements.
- Optional feature requirements.
- Complex requirements.

Utiliza una identificación estable:

- BPP2-ARC-XXX: arquitectura.
- BPP2-EXT-XXX: extracción.
- BPP2-TRF-XXX: transformación.
- BPP2-LOD-XXX: carga.
- BPP2-RES-XXX: resiliencia.
- BPP2-CCH-XXX: caché.
- BPP2-IDM-XXX: idempotencia.
- BPP2-MET-XXX: metadata.
- BPP2-CLI-XXX: ejecución CLI.
- BPP2-API-XXX: endpoints.
- BPP2-SEC-XXX: seguridad.
- BPP2-REG-XXX: regresión.
- BPP2-TST-XXX: validación.

Cada requisito debe ser:

- Atómico.
- Inequívoco.
- Verificable.
- Trazable.
- Independiente cuando sea posible.
- Consistente con el briefing.
- Consistente con las decisiones aprobadas.

Ejemplos orientativos:

### Ubiquitous

BPP2-ARC-001

The business performance pipeline shall access telemetry_events in read-only mode.

### Event-driven

BPP2-CLI-001

WHEN the pipeline entry point is executed from the configured CLI environment, the system shall invoke the main Prefect flow.

### Unwanted behaviour

BPP2-RES-001

IF an optional task fails, THEN the main flow shall record the captured error without interrupting the successful execution of its critical stages.

### State-driven

BPP2-CCH-001

WHILE a valid cached transformation result exists for the same input identity and transformation version, the pipeline shall reuse that result.

### Idempotencia

BPP2-IDM-001

WHEN the same source dataset is processed repeatedly for the same reporting dimensions and period, the resulting business KPI records shall remain equivalent.

Estos ejemplos son orientativos.

Adapta los requisitos al lenguaje y las convenciones reales del proyecto.

No agrupes varios comportamientos independientes en un único requisito.

Cada requisito deberá incluir:

- ID.
- Tipo EARS.
- Declaración normativa.
- Prioridad.
- Referencia de origen.
- Criterio de aceptación.
- Método de verificación.
- Dependencias, si existen.

---

## 20. Estrategia de testing

Define una estrategia de validación que incluya:

### Tests unitarios

- Fórmulas individuales de cada KPI.
- Límites temporales.
- Datos nulos.
- Denominadores cero.
- Eventos duplicados.
- Eventos tardíos.
- Generación de claves de caché.
- Clasificación de errores.
- Funciones de transformación.

### Tests de integración

- Extracción desde PostgreSQL.
- Persistencia en el esquema reporting.
- Constraints.
- Upsert.
- Transacciones.
- Rollback.
- Metadata de ejecución.
- Persistencia y reutilización de resultados de caché.

### Tests de resiliencia

- Fallo transitorio de conexión.
- Recuperación tras un reintento.
- Agotamiento de reintentos.
- Fallo permanente.
- Fallo de una task opcional.
- Fallo crítico durante la carga.
- Reejecución después de un fallo.
- Fallo y registro de metadata.

### Tests de idempotencia

- Ejecutar dos veces sobre el mismo conjunto de datos.
- Comparar resultados completos de negocio.
- Verificar ausencia de duplicados.
- Verificar actualización correcta ante nuevos datos.
- Ejecutar ventanas solapadas.
- Simular ejecuciones concurrentes.

### Tests de caché

- Primera ejecución sin caché.
- Segunda ejecución con los mismos datos.
- Reutilización dentro de una hora.
- Invalidación por cambios en los datos.
- Invalidación por cambios de parámetros.
- Expiración del resultado.

### Tests de API

- Consulta de última ejecución.
- Ausencia de ejecuciones previas.
- Disparo manual del pipeline.
- Consulta de KPIs.
- Autenticación.
- Autorización.
- Validación del contrato.
- Respuestas de error.
- Gestión de concurrencia.

### Tests de regresión

- GET /telemetry/report conserva su contrato.
- El módulo técnico de análisis permanece intacto.
- telemetry_events no recibe escrituras del pipeline.
- Los contratos existentes de eventos no cambian.
- Las funcionalidades anteriores continúan operativas.

### Tests E2E

- Ejecutar el comando CLI obligatorio.
- Validar el flow completo.
- Verificar los resultados mediante SQL.
- Consultar los KPIs mediante la API.
- Comparar resultados con un dataset sintético de referencia calculado independientemente.

Los tests deben ser reproducibles.

Utiliza bases de datos aisladas y datos sintéticos o expresamente autorizados.

No ejecutes pruebas destructivas sobre datos reales.

---

## 21. Trazabilidad

Genera una Requirements Traceability Matrix (RTM).

Formato mínimo:

| Requisito del ejercicio | Documento fuente | ID EARS | Componente | Test | Tarea | Evidencia esperada |
|---|---|---|---|---|---|---|

La matriz deberá cubrir todos los puntos incluidos en:

- Fase 1: Flows y tasks.
- Fase 2: Resiliencia.
- Fase 3: Idempotencia.
- Fase 4: Ejecución mediante script.
- Fase 5: Endpoints.
- Checklist oficial de evaluación.

Cada requisito evaluable deberá disponer de al menos un requisito EARS y un método de verificación.

No puede quedar ningún requisito oficial sin representación en la matriz.

Diferencia entre:

- Requisitos obligatorios del ejercicio.
- Requisitos heredados de la Parte 1.
- Requisitos impuestos por AGENTS.md.
- Requisitos derivados de la arquitectura.
- Mejoras propuestas pendientes de aprobación.

---

## 22. Artefactos SDD obligatorios

Genera los artefactos siguiendo las convenciones existentes del proyecto.

### 22.1. SPEC

Debe incluir:

- Contexto.
- Objetivos.
- Alcance.
- Fuera de alcance.
- Referencias.
- Baseline actual.
- Requisitos funcionales.
- Requisitos no funcionales.
- Requisitos EARS.
- Contratos.
- Restricciones.
- Criterios de aceptación.
- Dependencias.
- Riesgos.
- Decisiones pendientes.
- Definition of Done.

### 22.2. PLAN

Debe incluir:

- Estrategia de implementación.
- Análisis arquitectónico.
- Estructura de componentes.
- Diagrama del flow.
- Dependencias entre tasks.
- Modelo de persistencia.
- Estrategia de resiliencia.
- Estrategia de caché.
- Idempotencia.
- Concurrencia.
- Seguridad.
- Metadata.
- Integración CLI.
- Integración API.
- Estrategia de testing.
- Plan de rollback.
- Fases de ejecución.
- Gates de validación.

Incluye diagramas Mermaid cuando aporten valor.

### 22.3. TASKS

Cada tarea deberá contener:

- ID único.
- Título.
- Descripción.
- Requisitos EARS asociados.
- Dependencias.
- Ficheros afectados.
- Criterios de aceptación.
- Tests.
- Evidencia esperada.
- Estado.
- Gate de autorización, cuando corresponda.

Organiza las tareas en orden de dependencia.

No generes tareas ambiguas como "implementar resiliencia" sin descomponer su alcance.

### 22.4. Matriz de trazabilidad

Genera o integra una RTM completa.

### 22.5. Informe de reconciliación

Documenta:

- Estado de partida.
- Documentos analizados.
- Discrepancias.
- Dependencias.
- Riesgos.
- Bloqueos.
- Decisiones pendientes.
- Impacto sobre el SDD.

### Ubicación

Reutiliza la estructura SDD existente.

Si no existe una convención aplicable, propón una estructura similar a:

    specs/
    └── business-performance-pipeline-part-02/
        ├── spec.md
        ├── plan.md
        ├── tasks.md
        ├── traceability-matrix.md
        └── reconciliation-report.md

No sobrescribas los artefactos históricos de la Parte 1.

---

## 23. Fases previstas de implementación

Organiza el PLAN y TASKS siguiendo, como mínimo, estas fases:

### F00 — Baseline y reconciliación

- Revisión del contexto.
- Estado de Git.
- Validación del diseño aprobado.
- Validación de los KPIs.
- Validación de los eventos.
- Identificación de bloqueos.
- Aprobación del SDD.

### F01 — Preparación técnica

- Dependencias.
- Imports.
- Configuración.
- Verificación de esquema y tabla reporting.
- Migraciones estrictamente necesarias y autorizadas.

### F02 — Pipeline ETL

- Extracción.
- Transformación.
- Carga.
- Flow principal.
- Validación individual de KPIs.

### F03 — Resiliencia

- Reintentos.
- Clasificación de errores.
- Task opcional.
- return_state=True.
- Caché de transformaciones.

### F04 — Idempotencia y observabilidad

- Constraints.
- Upsert.
- Transacciones.
- Concurrencia.
- Metadata.
- Registro de errores.

### F05 — CLI

- Punto de entrada.
- Configuración.
- Argumentos, si corresponden.
- Códigos de salida.
- Documentación.
- Verificación del comando.

### F06 — API de reporting

- Estado de última ejecución.
- Ejecución manual.
- Consulta de KPIs.
- Contratos.
- Integración con autenticación y autorización.

### F07 — Validación integral

- Tests unitarios.
- Tests de integración.
- Tests de resiliencia.
- Tests de idempotencia.
- Tests de caché.
- Tests de regresión.
- Tests E2E.
- Validación de todos los KPIs.

### F08 — Documentación y entrega

- Actualización controlada de PIPELINE_DESIGN.md.
- Evidencias.
- Informe final de implementación.
- Revisión del checklist oficial.
- Preparación del contrato para la Parte 3.

---

## 24. Control de cambios sobre el diseño aprobado

PIPELINE_DESIGN.md constituye el diseño de referencia.

No generes una nueva arquitectura que sustituya a la aprobada.

Las actualizaciones posteriores deberán:

- Mantener la intención original.
- Documentar el cambio.
- Justificar su necesidad.
- Identificar los requisitos afectados.
- Preservar el historial de decisiones.
- Obtener aprobación cuando modifiquen decisiones relevantes.

Las ampliaciones necesarias para documentar el comando CLI y la frecuencia de reporting deben incluirse como tareas explícitas.

Si una modificación afecta a fórmulas, nombres, tablas, constraints, contratos o seguridad, no podrá tratarse como una simple corrección editorial.

---

## 25. Fuera de alcance

Quedan fuera de este ejercicio:

- Implementación del dashboard de la Parte 3.
- Rediseño del sistema de telemetría.
- Modificación del frontend de captura.
- Redefinición de los KPIs.
- Migración general de la arquitectura HealthCore.
- Sustitución del sistema de autenticación.
- Introducción de infraestructura distribuida innecesaria.
- Automatización avanzada de scheduling, salvo requisito aprobado.
- Modificaciones no relacionadas con este pipeline.
- Refactorizaciones oportunistas.

---

## 26. Definition of Done del futuro desarrollo

La implementación posterior solo podrá considerarse completa cuando:

- Exista data/pipelines/pipeline.py.
- Exista al menos un flow con tres tasks ETL.
- Exista al menos una task opcional.
- Se gestione explícitamente su estado mediante return_state=True.
- Las tasks externas tengan políticas de reintentos justificadas.
- Una transformación tenga cache_key_fn y cache_expiration.
- La caché sea funcional y esté probada.
- La carga sea idempotente.
- Se registre la metadata obligatoria de cada ejecución.
- El comando CLI funcione.
- Existan los tres endpoints de reporting.
- Los contratos coincidan con el briefing.
- Los KPIs coincidan con sus definiciones oficiales.
- La tabla de destino coincida con el diseño.
- La telemetría técnica permanezca intacta.
- Los tests de regresión sean satisfactorios.
- La documentación se encuentre actualizada.
- Todos los requisitos oficiales estén cubiertos por evidencias verificables.
- Se hayan respetado los gates de AGENTS.md.

No declares requisitos superados basándote únicamente en inspección estática cuando requieran evidencias de ejecución.

---

## 27. Resultado esperado de esta sesión

En esta sesión debes:

1. Analizar el contexto del repositorio.
2. Verificar el baseline de la Parte 1.
3. Reconciliar briefing, diseño, telemetría e implementación existente.
4. Identificar contradicciones y dependencias.
5. Generar el SPEC con EARS.
6. Generar el PLAN.
7. Generar las TASKS.
8. Generar la matriz de trazabilidad.
9. Generar el informe de reconciliación.
10. Revisar la consistencia de todos los artefactos.

Finalmente, presenta un resumen con:

- Documentos generados.
- Número de requisitos EARS.
- Requisitos por categoría y prioridad.
- Número de tareas.
- Decisiones arquitectónicas propuestas.
- Discrepancias detectadas.
- Bloqueos P0 y P1.
- Decisiones pendientes de aprobación.
- Cobertura del checklist oficial.
- Estado de preparación para implementar.

Clasifica el resultado como:

- READY FOR IMPLEMENTATION.
- READY WITH CONDITIONS.
- BLOCKED.

Detén la ejecución al finalizar la generación y validación del SDD.

No comiences la implementación hasta que el SPEC, PLAN y TASKS hayan sido revisados y se haya obtenido la autorización correspondiente conforme a AGENTS.md.
