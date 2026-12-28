# Autorización del perfil sintético

Fecha de registro: 2026-12-17, Europe/Madrid.
Evidencia: el propietario respondió **«autorizo»** a la pregunta sobre el perfil
de calendario, plazo, reapertura y matriz de permisos del paquete presentado.
No se inventa identidad, hora de firma ni referencia de revisión de Cumplimiento.

Quedan ratificados para el prototipo:

- Mes calendario UTC y ejecución propuesta del mes anterior el día 1 a las 00:15 UTC.
- Calendario de prueba lunes–viernes con referencias observadas OPM federal y
  GOV.UK Inglaterra/Gales, versión `reference2027-20261217`.
- Plazo global a las 09:00 UTC del primer laborable más temprano entre US/UK.
- Reapertura automática de los dos meses calendario cerrados más recientes;
  correcciones anteriores mediante backfill manual autorizado y con linaje.
- Publicación completa, conservación de la última válida ante datos incompletos
  y ausencia de ceros sin evidencia de cobertura.
- Diseño de acceso por rol y países explícitos: lectura direction/compliance,
  estado también technology/admin, corridas technology/admin y backfill admin.

El contenido aprobado está identificado por el hash de las secciones `calendar`,
`reopening`, `publication` y `proposed_permissions` en
[business-policy-proposal.json](business-policy-proposal.json). El archivo mantiene
su nombre histórico; su estado actual es autorizado para el perfil sintético.

Esta autorización no afirma que existan permisos concedidos en código, schedules,
manifiestos, tablas de reporting, endpoints o ETL. Tampoco autoriza por sí sola
introducir Prefect, migrar el estado compartido, desplegar, hacer commits, push o PR.
La pregunta respondida ratificaba el perfil; el alcance separado de Parte 2 sigue
pendiente. No se volverán a pedir estos mismos valores para ese prototipo.

La revisión real de Claire Whitfield, la retención, los calendarios corporativos y
el acceso internacional real continúan pendientes. Las referencias públicas no
se convierten en un calendario real de clínicas por esta aprobación de pruebas.

El siguiente trabajo técnico pendiente es el manifiesto de cierre de fuentes
(BPP-T06): comprobar cobertura, actividad, calidad y clínicas esperadas antes de
publicar un mes. El outbox y un scanner terminado no sustituyen esa evidencia.
