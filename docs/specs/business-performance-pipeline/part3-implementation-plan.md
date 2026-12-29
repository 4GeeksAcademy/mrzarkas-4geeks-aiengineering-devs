# Parte3 — subflows y pack mensual sintético

Autorización: «Ponte con la parte 3»; push/PR al final conjuntamente con Parte2.
Baseline699394a y contratos de part3-contract-baseline.json. Misma rama; no crear
otro ETL, aplicación, dependencia, migración ni contrato público. Memory Bank,
Rules, fuentes, auth, infraestructura y telemetría quedan intactos.

## Criterios

- SF01: tres subflows reales de extracción/transformación/publicación, con una
  task existente en cada hijo. Sólo UUID/valores pequeños, sin payload ni secretos.
- SF02: mismo cálculo, filas y output_hash que el pipeline directo de Parte2;
  replay no crea generación ni duplica filas. Core IO/DTO/versiones sin cambios.
- SF03: el coordinador sólo confirma Completed mediante marker PostgreSQL;
  un hijo Completed sin publicación no certifica éxito.
- SF04: gap/errores permanentes preservan Incomplete, reintentos transitorios
  siguen en las tasks; fallo tras transformar recupera el checkpoint durable.
- SF05: cancelación atraviesa padre/hijo y mantiene recuperación/metadata durable.
  Correlación PostgreSQL del padre; relaciones padre/hijos en Prefect local.
- PK01: pack Markdown mensual con exactamente cuatro KPI por clínica, USD/GBP
  separados, números Decimal exactos y sin nuevos indicadores o campos sensibles.
- PK02: preparación del pack lee el servicio mensual existente: ausencia de
  publicación de un país impide generar un pack parcial; sin escrituras de fuentes.
- SF06: pruebas Prefect reales y suite completa sintética pasan, contratos
  congelados verificados y revisión de entrega; sin publicar Git durante el trabajo.

El renderizador puro formatea un DTO y no certifica cobertura. El operador local
usa prepare_board_pack con una factory sintética confiable y el servicio existente.
No se introduce dashboard/UI, nuevos permisos ni almacenamiento/exportación
automática de datos. La muestra de entrega sólo contiene datos sintéticos.

Calendario ratificado2027 y límites previos de operación/revisiones conservados.
La comparación antes/después usa las funciones congeladas de Parte2 y sus
checkpoints; las pruebas de estructura cambian para recorrer tareas en los hijos.
