# Revisión Chrome nativa — 2026-11-04

Herramienta: cua_repl con cua.getApp(com.google.Chrome), pestaña nueva http://localhost:13380. No browser connector disponible; aplicación nativa sí disponible. Inspección por AX y screenshots devueltos en la sesión, sin scripts inyectados ni datos reales.

| Comprobación | Resultado observado |
|---|---|
| Escritorio | PASS: cabecera/hero/imagen, tarjetas en dos columnas y sección institucional legibles, sin solapamientos |
| Teclado | PASS: Tab enfoca Saltar al contenido; Enter navega #contenido; Tab enfoca Explorar herramientas; Enter navega #herramientas; Tab incidencias y siguiente Tab Management; screenshot muestra anillo de foco visible |
| Destino Management | PASS: Enter abre localhost:18381/management/; AX muestra formulario JWT vacío, Catálogos/Maestros/Auditoría, sin cargar datos |
| Móvil | PASS: Device toolbar Responsive 393×852; cabecera/navegación y hero adaptados, imagen cargada; tarjetas en una columna; scroll de sección institucional y footer completos sin desbordamiento visible |
| Console | Sin mensajes durante el recorrido inicial; luego un warning de chrome-extension browser-integration.js, port disconnected from addon. No error de aplicación observado |
| Historial interno | PASS: /internal/incident-history muestra campos JWT/UUID vacíos, Consultar cronología/Desconectar, aviso sintético y enlace de vuelta; screenshot escritorio inspeccionado |
| Recursos/destinos | 12 recursos HTTP200 y backoffice/incidencias/Management HTTP200 en la validación previa; forwarding 401/422/403/200/503 cubierto por test frontend |
| Restauración | Device toolbar desactivada y DevTools cerradas; pestaña de validación cerrada. No cambios de perfil ni acceso a otras cuentas |

Límite: viewport móvil emulado, no dispositivo físico; visual QA no es una auditoría exhaustiva de accesibilidad. No se introdujeron credenciales ni se modificaron registros durante el recorrido.
