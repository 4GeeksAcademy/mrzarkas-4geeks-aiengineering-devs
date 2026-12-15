# Incremento autorizado: respuesta HTTP de tres contadores

Fecha2026-12-15; rama feature/telemetry-http-receipt; baseline de9457e24120e1fbc091c11383c3aa6526f53063. El propietario aprobó PostgreSQL yTypeAdapter, solicitó explicación del cambio HTTP yautorizó expresamente la propuesta completa con «autorizo este nueva propuesta, adelante».

## Requisitos y aceptación vigentes

Se conserva TEL-STO-002/ADR-001 yelmodelo original. Este incremento sustituye desdeahora la adaptación de TEL-STO-005/ADR-002 paraHTTP:200exactamente received/stored/rejected después delcommit,enteros no negativos,N=M+R. AC-STO-03 pasa a exigir bodies5/5/0,5/3/2,4/0/4 yfilas5/3/0. Losrecibos internos permanecen received para no alterar ServerQueue/sinks.

Se autoriza la excepción frontend de TEL-STO-008/AC-STO-08: el móduloJS acepta los ACK deuna yde tres claves durante transición,validando claves exactas,invariante,enteros/tamaño. Un lotemixto reconocido sefinaliza sinretryaunque rejected>0. No se da albackend permiso para admitir eventos/productores inválidos ni se debilita seguridad.

## Tareas

1. ModeloHTTPseparado yrouter; clientecompatible sin tocarTelemetryEvent niinsert/commit/pool.
2. TestsHTTPunit/SQLreal,errores503,sinksintactos yACKcliente válido/malformado/transición sinduplicación porretry.
3. Actualizar exclusivamente el contratoOpenAPI de esta ruta ytiposgenerados; READMEsbilingües ytrazabilidadaditiva.
4. ValidaciónaisladaPostgreSQLnuevo,tmpfs yfixtures; preservarreportes anteriores. SuitesNode/Next,tipo/build yE2E con fuentesactuales.
5. Activaciónlocalsintética coordinada:clientecompatibleprimero,asegurarrecarga declientesantiguos,luegobackendtrescontadores. No migraciones niinfra nueva. VerificarJSONrealmixto/SQL sin tocarnegocio ni datosreales.

## Límites

El cambio está autorizado como implementación/validación del nuevo contrato yexcepciónfrontend. No autoriza nuevos commits/push/ediciónPRfuncional por la aprobación anterior de documentos. No altera evidenciahistórica ni declaraqueelfrontendpermaneceintacto enestenuevoincremento. ElJSONfinalsatisfaráelcriteriodelbody; PostgreSQL/TypeAdaptersiguenaprobadosporpropietario, sinfabricaraceptaciónevaluador.
