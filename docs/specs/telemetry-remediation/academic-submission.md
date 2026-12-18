# Entrega académica de telemetría — 2026-12-18

Estado: **entregada mediante cuatro PR abiertos para revisión académica**. No se
atribuye nota, aceptación de equivalencias, fusión ni autorización de producción.

| Ejercicio | PR | Commit de implementación |
|---|---|---|
| 1 | [docs: telemetry design plan](https://github.com/4GeeksAcademy/mrzarkas-4geeks-aiengineering-devs/pull/4) | `05f2207` |
| 2 | [feat: telemetry event capture](https://github.com/4GeeksAcademy/mrzarkas-4geeks-aiengineering-devs/pull/5) | `4172a39` |
| 3 | [feat: telemetry event storage](https://github.com/4GeeksAcademy/mrzarkas-4geeks-aiengineering-devs/pull/6) | `1a0d149` |
| 4 | [feat: telemetry report endpoint](https://github.com/4GeeksAcademy/mrzarkas-4geeks-aiengineering-devs/pull/7) | `1e2fec9` |

Todos apuntan a main, en orden1→2→3→4. Los posteriores llevan los commits previos;
los cuerpos incluyen comparación de la etapa y enlace al PR anterior. No se fusiona
automáticamente. Almacenamiento ya tenía PR2/3 fusionados; el nuevoPR6 aporta la
remediación/evidencia actual. Su commit no modifica frontend respecto a captura.

La entrega aislada excluye el pipeline de negocio y Prefect. Conserva la API central
existente; PostgreSQL y los contratos/transportes equivalentes están explicados.
Validaciones: **898backend/0skips**, **78frontend**, **98etapa captura**, contratos,
tipos y build nativo por defecto. Chrome real verifica lote20/200 y operaciones de
inventario; SQL muestra8columnas,3índices secundarios y5filas técnicas/de negocio.
Se adjuntan recibo mixto3/1/2 y JSON real de /telemetry/report con3métricas.

La herramienta nativa no pudo obtener DevTools manual. Se aporta la traza real del
Chrome automatizado y figuras renderizadas de red/SQL, claramente etiquetadas como
equivalentes. Una captura real del backoffice después de desconectar evita mostrar
credenciales. El docente debe aceptar estas equivalencias; no se finge literalidad.
Extras de métrica agregada de login y dashboard técnico no implementados.

Los servidores/DB de prueba son temporales, sintéticos y sin volúmenes compartidos.
No se publicaron claves, JWT, estados privados, dumps ni el briefing previo sin
seguimiento. Tu rama original y todos sus archivos preexistentes permanecen intactos;
la entrega se hizo desde una copia aislada y los cambios de negocio siguen separados.
