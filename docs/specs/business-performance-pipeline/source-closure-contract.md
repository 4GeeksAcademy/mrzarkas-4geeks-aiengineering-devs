# Contrato de cierre de fuentes — preparación de BPP-T06

Actualización 2026-12-17: el siguiente «continua» autorizó el incremento interno
descrito en `source-closure-plan.md`. Evaluador y persistencia auxiliar0019 están
implementados para snapshots sintéticos con controles explícitos; no existe
emisor real de atestaciones ni publicación/ETL/endpoint. El texto de diseño
inferior conserva el alcance que se presentó antes de esta continuación.

Estado: **DISEÑO PARA IMPLEMENTACIÓN POSTERIOR**, 2026-12-17.
El perfil sintético está autorizado; este documento concreta el siguiente trabajo,
sin crear tablas, endpoints, conexiones ni un pipeline ejecutable.

Un manifiesto de cierre debe distinguir un mes sin actividad de un mes no observado.
No basta con que el outbox esté vacío, el scanner haya terminado una página o el
reporte técnico devuelva cero. Se conserva el requisito BPP-REQ-007: ante cobertura
o actividad no reconciliada, mantener la última publicación válida y marcar el
periodo incompleto.

## Entrada y resultado propuestos

| Grupo | Datos mínimos | Regla |
|---|---|---|
| Identidad | fuente/instancia, entorno, país, `month_start`, fin exclusivo, versión del contrato | Ámbito confiable del servidor; mes UTC autorizado |
| Catálogo esperado | versión y lista de clínicas; departamentos aceptados | No inventar clínicas ni asumir que dos fixtures representan doce sedes reales |
| Cobertura | intervalo observado, huecos y referencia de evidencia de la fuente | El intervalo debe cubrir el periodo completo para afirmar cierre |
| Actividad | movimientos y episodios esperados; observaciones de lote; capturas reconciliadas | Reconciliar hechos, no equiparar unidad de consumo a número de eventos |
| Calidad | campos ausentes, conflictos de identidad/country/currency, lotes desconocidos | Sin defaults, alias de tipos o descartes que hagan parecer completo el mes |
| Entrega | pendientes/conflictos del outbox y receipt comprobado | Pendiente cero ayuda, pero no sustituye cobertura ni calidad |
| Snapshot | instante, hash de entradas normalizadas, versiones de calendario/cálculo | Lectura consistente y read-only; no modificar `telemetry_events` |
| Resultado | `Complete` o `Incomplete`, motivos tipados y referencias de evidencia | Sólo `Complete` permite publicar; no incluir cuerpo, actor, paciente o secretos |

Los nombres son un contrato interno propuesto, no un nuevo DTO público aprobado.
La evidencia de cobertura deberá proceder de un control autorizado de la fuente;
no se reconstruye desde silencio de eventos. Los tests pueden usar controles
sintéticos explícitos, sin presentarlos como prueba de operación real.

## Criterios de aceptación del siguiente incremento

1. Fuente con actividad y cero capturas produce `Incomplete`, nunca ceros publicados.
2. Cero actividad produce cero KPI únicamente con catálogo, cobertura y calidad válidos.
3. Evento sin coste/moneda, consumo sin departamento, stockout sin episodio o
   caducidad sin lote impide cerrar su publicación conforme al contrato de los cuatro KPI.
4. Duplicado idéntico se cuenta una vez; contenido conflictivo impide cerrar el grupo.
5. País o moneda incompatibles dentro de una clínica-mes se señalan sin sumar USD y GBP.
6. Recepción tardía pertenece al mes del hecho; aplica la ventana autorizada de dos
   meses cerrados y solicita backfill explícito fuera de ella.
7. Snapshot/manifiesto y estado se conservan para comparar/reanudar; no se declara
   publicación confirmada a partir de RAM ni de un resultado de commit desconocido.
8. Output y logs quedan agregados o tipados, sin PHI, cuerpos ni credenciales; origen
   read-only y ámbitos regionales definidos por la política sintética autorizada.

## Dependencias y límites

Trazabilidad: BPP-REQ-003/006/007/013/019, BPP-T06 y fases de extracción/publicación
posteriores. El diseño existente ya propone snapshots, staging, linaje y fencing;
esta preparación no los implementa ni marca esas tareas como terminadas.

Primero debe acordarse el alcance de implementación de Parte 2, incluyendo la
persistencia de manifiestos/reporting, roles de pruebas, dependencias y contratos.
La autorización del calendario y la matriz de diseño no crea por sí misma esos
recursos. Uso real, retención y acceso internacional siguen sujetos a revisión real.
