# Plan — Business Performance Pipeline

Estado: diseño documental, **DESIGN_WITH_DEPENDENCIES**. [Spec](spec.md), [tasks](tasks.md), [diseño evaluable](../../../data/pipelines/PIPELINE_DESIGN.md). Ninguna tarea de Partes 2/3 se ejecuta por este plan.

## Parte 1 y baseline

1. Contexto obligatorio leído en orden; índices/Rules/conventions/README/arquitectura/SDD/código/migración/pruebas inspeccionados. Sólo AGENTS raíz encontrado.
2. Git inicial limpio main=origin/main=6919c36; fetch/pullFF correctos; rama feature/business-performance-pipeline-design creada. Sin cambios de base ni integración pendiente de telemetría inspeccionada.
3. La ausencia inicial de briefing se resolvió al aportar el propietario healthcore-BRIEFING.md. Este documento fija cuatro KPI de suministros, cadencia mensual y destino exacto. Permanece intacto y sin seguimiento.
4. La auditoría distingue catálogo, implementación, pruebas de unidad actuales y evidencia histórica SQL. Pasaron 159 pruebas enfocadas; no se ejecutaron nuevas pruebas DB ni Supabase. El reporte técnico solicitado está ausente.
5. Diseño y SDD documentan D01–09, DEP01–13, AC01–12 y doce escenarios, sin código nuevo.
6. Validar texto, enlaces, Mermaid, trazabilidad, Git regression guard, diff completo de archivos nuevos y validate-delivery. Sólo si PASS documental, staging de archivos propios, commit solicitado y push sin force. No PR automático. No incluir briefing aportado por el propietario sin disposición explícita; diseño autocontenido conserva sus contratos necesarios.

## Parte 2 — gates secuenciales obligatorios

| Gate | Actividades y salida requerida | Riesgo / criterio de paso |
|---|---|---|
| G0 negocio/semántica | Ratificar created/completed, departamento, lote distinto, coste/correcciones, moneda, calendario y caducidad | Decisiones aprobadas sin alterar KPI ni granularidad; no inventar umbral de caducidad |
| G1 privacidad/seguridad/entorno | Revisión de Claire; autorización concreta de permisos, conexiones, Prefect, infraestructura y nuevas migraciones | Datos sintéticos sin PHI, credenciales separadas y DB aislada |
| G2 fuentes | Implementar cuatro eventos canónicos con campos completos y control de cierre, en incremento autorizado | Hechos sintéticos tras commit; eventId estable; sin equivalencias silenciosas |
| G3 datos/orquestación | Migraciones reporting, snapshots, funciones puras, staging, upsert, fencing, checkpoints y Prefect | AC01–09 en PostgreSQL aislado; aritmética exacta y ninguna publicación parcial |
| G4 aplicación | Paquete reporting en API central, dispatcher durable y permisos aprobados | AC10/11; contratos del briefing, 202 asíncrono y ausencia de ETL en routers |
| G5 entrega | Regresión pertinente, smoke HTTP, revisión de seguridad y validate-delivery | Pruebas apropiadas y revisión PASS; sin atribuir aprobación de producción |

No instalar paquetes ni preparar infraestructura en esta fase. Ajustar límites/retries/timeouts sólo mediante benchmarks y faulttests, no ampliar pruebas por rutina. Optimización incremental exige ingestion/change tracking probado; el diseño inicial con scan completo es opción correcta a pequeño volumen, no promesa de escala infinita.

## Parte 3 — evolución condicionada

Subflows por país y fase mantienen RunContext, SnapshotRef y OutputRef. El pack y dashboard consumen el mismo contrato. Se incorporan alertas calibradas de volumen/completitud, runbooks, backfill y pruebas de restauración, con retención aprobada. Cada expansión requiere alcance propio y aprobación cuando toque recursos protegidos; FX e indicadores de pacientes quedan fuera de esta evolución.

## Definición de salida

Parte 1 PASS documental requiere evidencia en delivery-review. Partes 2/3 permanecen PENDING. Commit y push fueron solicitados expresamente, condicionados a superar los gates documentales. No hay autorización de PR, merge o despliegue. Si la publicación falla, conservar el commit local y reportar el comando pendiente, sin force ni reset.
