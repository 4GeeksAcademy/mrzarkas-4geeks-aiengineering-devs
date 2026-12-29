# Política autorizada para el pack mensual sintético

Fecha de preparación: 2026-12-17, Europe/Madrid.
Estado: **PERFIL SINTÉTICO AUTORIZADO; NO IMPLEMENTADO NI ACTIVADO**.

El propietario respondió «autorizo» al perfil y la matriz de permisos presentados.
Registro: [synthetic-policy-authorization.md](synthetic-policy-authorization.md).

Este documento concreta las decisiones que faltan para preparar la Parte 2. No
implementa ETL, concede permisos ni sustituye una revisión real de Cumplimiento.
La captura de los cinco eventos ya tiene evidencia técnica separada; eso no
demuestra que un mes esté cerrado ni que sus datos sean completos.

## Lo que ya fija el briefing

El entregable es el Monthly Clinic Supply Performance Report: cuatro KPI de
suministros, una fila por clínica y mes calendario UTC, con US/USD y UK/GBP
separados. Debe estar disponible el primer día laborable del mes siguiente.
No incorpora pacientes, diagnósticos ni PHI, tampoco cambia el reporte técnico.

El briefing no define la hora límite, el calendario corporativo, la ventana de
reapertura o los nuevos permisos. El diseño publicado propone ejecutar el día 1
a las 00:15 UTC y reabrir dos meses cerrados; ahora están ratificados para este perfil sintético.
El informe semanal de Dirección citado en CONTEXT.md es otro entregable: esta
política no lo modifica.

## A. Decisiones autorizadas para el prototipo sintético

| ID | Política autorizada | Motivo y límite | Trazabilidad |
|---|---|---|---|
| CAL-01 | Mantener periodo `[primer día 00:00 UTC, primer día siguiente 00:00 UTC)` | El briefing fija UTC; no reclasificar eventos por hora de clínica o recepción | BPP-REQ-002/006/011 |
| CAL-02 | Iniciar la corrida del mes anterior el día 1 a las 00:15 UTC | Ya propuesto en el diseño; ejecutar pronto no equivale a completar o publicar | BPP-REQ-003/016; diseño §11 |
| CAL-03 | Para el calendario de prueba, usar lunes–viernes y las fechas observadas OPM federal / GOV.UK Inglaterra-Gales, versionadas | Londres y Mánchester están en Inglaterra. Estas referencias no prueban horarios de clínicas, festivos estatales/locales ni cierres corporativos | BPP-REQ-003; DEP07 |
| CAL-04 | Plazo global: el **más temprano** de los primeros laborables US/UK, a las **09:00 UTC** | Evita llegar tarde al mercado que abre antes. Las 09:00 son una decisión del propietario para el prototipo, no un dato del briefing | BPP-REQ-003 |
| CAL-05 | Sin calendario aprobado para el año, bloquear la programación y solicitar una versión válida | No usar silenciosamente sólo fines de semana ni un calendario de otro territorio | BPP-REQ-003/019 |
| REV-01 | Recalcular automáticamente los **dos meses calendario cerrados más recientes**, al detectar cambios | Mantiene la propuesta D09; no equivale a 60 días ni limita cuánto puede tardar un evento | BPP-REQ-011/012 |
| REV-02 | Cambios más antiguos generan backfill manual autorizado, sin descartarlos ni declararlos corregidos | Conserva periodo original, linaje, hashes y generación; una corrida antigua no puede sobrescribir una nueva | BPP-REQ-010/012/014/015 |
| PUB-01 | Publicar sólo un pack completo del mismo mes para todas las clínicas esperadas en el ámbito aprobado | Si faltan datos, mantener la última publicación válida y marcar el periodo incompleto; no convertir ausencias en ceros | BPP-REQ-007/010/019 |

Las 09:00 UTC son las 10:00 en Madrid en invierno y las 11:00 en verano. No se
deduce una zona horaria de clínica: el modelo Clinic actual sólo registra país.
El propietario debe ratificar que el criterio de calendario y plazo representa
el pack corporativo; una clínica puede atender en festivos sin que ese día sea
laborable para quienes preparan o revisan el informe.

El mismo perfil está registrado, con autorización del propietario y sin aplicación de código, en
[business-policy-proposal.json](business-policy-proposal.json). Es un artefacto de
decisión; ningún servicio lee este archivo como configuración activa.

La alternativa de esperar al primer día laborable **en ambos** mercados sería
más tardía en algunos meses. No se recomienda asumirla sin una decisión explícita,
porque podría incumplir el plazo del mercado que abre antes.

## Ejemplos comprobados, no fechas de entregas ya programadas

Las referencias se consultaron en fuentes públicas el 2026-12-17. Hay doce ejemplos
para 2027 en [calendar-policy-examples.json](calendar-policy-examples.json).

| Mes de datos | Primera ejecución propuesta | Primer laborable US | Primer laborable UK | Plazo global propuesto | Hora en Madrid |
|---|---|---|---|---|---|
| Diciembre 2026 | 2027-01-01 00:15 UTC | 2027-01-04 | 2027-01-04 | 2027-01-04 09:00 UTC | 10:00 |
| Abril 2027 | 2027-05-01 00:15 UTC | 2027-05-03 | 2027-05-04 | 2027-05-03 09:00 UTC | 11:00 |

La corrida de 2027-03-01 tendría enero y febrero de 2027 en su ventana automática.
Una corrección de diciembre de 2026 requeriría backfill. La ventana no permite
inventar datos que nunca se capturaron ni reconstruir caducidades pasadas por inferencia.

El snapshot [calendar-reference-2027.json](calendar-reference-2027.json) conserva
URLs, alcance, fechas y hashes de las respuestas públicas. Incluye el 2027-12-31
observado por Año Nuevo 2028, publicado en la tabla OPM de 2028. No autoriza el
calendario completo de 2028: el plazo de enero de 2028 queda fuera de este snapshot.

## B. Diseño de acceso autorizado, sólo para implementación sintética futura

No se modifica la matriz de capacidades actual. Los roles ya existen, pero estas
capacidades de reporting **todavía no están concedidas**. Todo acceso requiere
Bearer válido y los `jurisdiction_ids` explícitos del token; un filtro de petición
no concede alcance. Scope vacío deniega. El pack de ambos países requiere ambos
países autorizados; no se devuelve un pack parcial como completo.

| Operación | Roles autorizados para el diseño | Restricción |
|---|---|---|
| Leer el pack (`reporting:read`) | direction, compliance | Sólo países asignados; sin eventos, snapshots ni payloads crudos |
| Leer estado de corridas (`reporting:status`) | direction, compliance, technology, admin | Sólo metadatos saneados y países visibles |
| Solicitar corrida (`reporting:run`) | technology, admin | País asignado y mes válido; aceptación durable asíncrona, no ETL dentro del router |
| Backfill (`reporting:backfill`) | admin | Capacidad adicional, petición expresa y referencia de autorización de la corrección; no acceso implícito por `reporting:run` |

No se heredan permisos de Inventory para reporting. El administrador técnico no
recibe lectura del pack por defecto; si se necesita soporte de los importes,
debe autorizarse ese acceso adicional. La emisión de tokens libres sigue limitada
al entorno sintético; esta propuesta no es un sistema de identidad de producción.

La implementación futura separaría, por país y entorno, lector de fuentes,
escritor de reporting, lector API y registro API de solicitudes pendientes. El
lector de fuentes sólo selecciona campos autorizados; no escribe en telemetría
ni lee actores, motivos o tablas de pacientes. El escritor de reporting no puede
modificar el origen. La API no recibe credenciales del worker ni lee staging crudo.
No se crean ahora roles SQL, conexiones, secretos, vistas ni políticas de RLS.
Filtrar por país en una base sintética compartida no demuestra aislamiento físico
o jurídico para uso real.

El prototipo utilizaría sólo PostgreSQL y orquestación local aislada. No se autoriza
Prefect Cloud u otro procesador externo. Introducir Prefect, migraciones reporting,
contratos HTTP y permisos requiere el alcance de implementación de Parte 2;
la existencia de este documento no los aplica ni los instala.

## C. Cierre de fuentes que aún falta implementar

El outbox sin pendientes y un scanner terminado no bastan para afirmar que un mes
está completo. BPP-T06 sigue pendiente. La fuente debe aportar un manifiesto por
país/mes que permita comprobar:

1. Catálogo y versión de clínicas esperadas, no asumir que dos fixtures representan
   las doce clínicas reales; departamentos y actividad esperada del ámbito.
2. Cobertura desde inicio hasta fin del periodo, campos obligatorios válidos y
   reconciliación de movimientos, episodios, capturas y lotes.
3. Pendientes o conflictos de entrega, intervalos no observados, datos ausentes y
   evidencia de cero actividad cuando corresponda.
4. Snapshot consistente de los cuatro tipos KPI, generación, hash y versiones de
   calendario/cálculo que justifican la publicación.

Los intentos rechazados no se convierten en un quinto KPI. Un flag sin lote no
prueba un batch distinto; coste, departamento o país desconocidos no se completan
con defaults. El requisito de calidad puede bloquear publicación aunque la
captura técnica funcione. No se desarrolla ese manifiesto en esta preparación.

## D. Revisión real de Cumplimiento y Gobierno del Dato

La aprobación del perfil sintético anterior no es una firma de Claire Whitfield.
Antes de uso real debe existir una revisión verificable que identifique finalidad,
campos, destinatarios, alcance regional, acceso internacional, ubicación/proveedores,
auditoría, retención por clase de dato y procedimiento de disposición/corrección.
No se reutilizan automáticamente los 24 meses históricos de Inventory ni los
plazos de retención propuestos en documentos anteriores de telemetría.

Para los tests se usan bases nuevas y desechables, sin PHI, sin purgas del estado
compartido ni activación real. La retención y los permisos reales siguen sin decisión.
No se contacta a Claire desde herramientas ni se fabrica un identificador de aprobación.

## Aprobaciones y próximo alcance

El propietario ratificó CAL-02–05, REV-01–02, PUB-01 y la matriz de
acceso para el **prototipo sintético** mediante «autorizo». CAL-01 y los cuatro KPI ya vienen del briefing.
Una corrección de estos valores debe actualizar la versión de la política, no
redefinir silenciosamente publicaciones pasadas.

Después puede autorizarse un alcance separado de Parte 2: manifiesto de cierre,
reporting en la API central, nuevas migraciones/roles limitados de tests, Prefect,
extract/transform/load y sus pruebas. Las 24 necesidades y 18 tareas conservan
estado pendiente. Ninguna aprobación genérica certifica gobernanza real, producción,
commit, push, PR o despliegue.
