# Pipeline mensual de negocio — runtime sintético local

La implementación ejecutable vive en `services/central-api/app/reporting`.
No duplicar ETL ni crear otra API en esta carpeta. El diseño y el expediente de
aceptación viven en `docs/specs/business-performance-pipeline`.

Desde `services/central-api`, el comando de planificación no conecta a fuentes:

```sh
uv run --frozen reporting-orchestrate --plan --at 2027-05-01T00:15:00+00:00
```

El runtime opt-in `reporting-orchestrate --country US --once` requiere PostgreSQL
local development/test con migraciones y controles sintéticos registrados por
el operador. Usar un proceso regional separado para UK. Calendario ratificado
2027, ejecución día1/00:15UTC y reapertura de dos meses cerrados. Ausencia de
cobertura queda Incomplete; no se inventa cero ni se suman USD/GBP.

Sólo se usan fuentes de suministros sintéticas, sin pacientes. Los snapshots,
salidas, marker, reservas y correlación de Prefect son durables en PostgreSQL;
el servidor/home de Prefect es temporal local. Sin Cloud ni despliegue compartido.
Las tres rutas normativas y polling mantienen el contrato de la API central.

El cierre técnico de Parte2 y la preparación de subflows están en
`part2-delivery-review.md` y `part3-preparation.md` del expediente. La Parte3 no
está implementada. No se autoriza uso clínico ni producción.

[English](README.md).
