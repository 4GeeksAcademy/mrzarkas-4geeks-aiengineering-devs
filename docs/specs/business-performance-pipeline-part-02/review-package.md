# Preparación de revisión y entrega Git

Preparado tras la indicación «continua». Referencia: main@6e84af8. La implementación conserva los hashes de la suite validada; no se ha vuelto a ejecutar la suite porque esta continuación añade únicamente documentación de revisión. [Informe de entrega](resilience-delivery-review.md) · [Conformidad](current-compliance.md) · [Validación reproducible](validation-recipe.md).

## Partición propuesta

Rama propuesta: `feature/business-performance-pipeline-resilience`, desde6e84af8, que ya contiene Parte1 y las correcciones de telemetría. La rama aún no se ha creado. Tres commits, en este orden:

| Lote | Mensaje propuesto | Contenido y dependencia |
|---|---|---|
| 1 | `feat(reporting): add synthetic execution diagnostics schema` | Modelo PipelineExecutionDiagnostic, nueva0026 y prueba de esquema/downgrade. No activa el runtime nuevo ni altera migraciones anteriores. |
| 2 | `feat(pipeline): add resilient cached execution and root CLI` | Paquete de data, pipeline.py y pruebas funcionales del incremento; README bilingües y ampliación aditiva del diseño. Depende del modelo/tabla del lote1. |
| 3 | `docs(pipeline): record part two reconciliation and validation` | Expediente SDD independiente, autorización, trazabilidad, informes y evidencias XML/JSON, incluida esta preparación. Depende del estado funcional de los lotes1/2. |

El lote2 mantiene juntos los cambios de orchestration/jobs/observability que se importan mutuamente: separar los archivos completos entre caché, CLI y worker produciría revisiones intermedias incoherentes. La persistencia y el expediente documental sí se separan por responsabilidad. No se modifican archivos para forzar una partición artificial.

El [manifiesto de lotes](review-package-files.json) asigna exactamente una vez cada archivo pendiente a su lote, con hash. `healthcore-BRIEFING.md` figura como EXCLUDED: era un archivo no rastreado del usuario antes del trabajo y debe permanecer fuera de staging/commits. No se propone `git add .`, squash, push, PR ni despliegue.

## Comportamiento que debe revisar el desarrollador

- La CLI delega en el dispatcher durable y exige marker de publicación para devolver0. No duplica ETL.
- El cálculo guarda agregados JSON y el índice Prefect por país/entorno, con TTL1hora e identidad completa de contenido/versiones. Un hit no omite staging, carga ni metadata.
- La task opcional utiliza return_state=True; Failed se registra aparte y conserva la publicación válida.
- La nueva0026 añade exclusivamente diagnósticos secundarios. Sólo se aplicó en PostgreSQL sintético aislado.
- Los reintentos distinguen fallos permanentes/transitorios; el workerAPI ejecuta Prefect fuera del loopASGI y termina antes de recuperar su reserva al cancelar.
- El KPI de caducidad conserva lotes distintos. Telemetría, contratos mensuales, autenticación y Parte3 permanecen intactos.

## Uso local para revisión

Comprobación segura desde la raíz, sin abrir una conexión de negocio:

```sh
services/central-api/.venv/bin/python data/pipelines/pipeline.py --help
```

Para ejecutar un mes, preparar explícitamente un PostgreSQL local development/test autorizado, migraciones vigentes, catálogos regionales, controles sintéticos completos y configuración Prefect privada. La CLI no carga.env automáticamente. Con esos prerrequisitos, el comando tiene esta forma:

```sh
services/central-api/.venv/bin/python data/pipelines/pipeline.py --country US --month-start 2027-02-01
```

El ejemplo2027-02 sólo será operativo cuando sea un mes cerrado conforme al reloj real y existan sus controles de cobertura. Hoy2026 no se ejecuta ni se simula ese reloj fuera de las fixturesQA. `BPP_COUNTRY` permite omitir --country; el default selecciona el mesUTC anterior. La limitación2027 permanece parcialmente conforme para uso general y no se amplía en esta preparación.

La receta de validación explica el entorno de pruebas con reloj2027 explícito; sus resultados son1079PASS y una prueba adicional de cancelación PASS. El PostgreSQL creado para esas pruebas ya está detenido. Los comandos de ejecución de negocio anteriores son instrucciones para un entorno preparado, no nuevas ejecuciones efectuadas en esta continuación.

## Comprobaciones previas a una operación Git autorizada

1. Mantener el mismo baseline y verificar que cada hash del manifiesto coincide; si aparece un cambio del usuario, detener la inclusión de ese archivo y revisar la partición.
2. Confirmar que el índice continúa vacío y que el briefing conserva su hash original.
3. Revisar todos los lotes y sus dependencias; conservar pruebas, evidencias históricas y la limitación del calendario.
4. Crear rama y commits únicamente después de autorización expresa. AGENTS.md establece: «Solo se puede crear un commit […] y el desarrollador aprobo expresamente el commit».

Esta preparación es documental y está terminada. La autorización anterior para el prototipo sintético no autorizó commits/push/PR. La siguiente decisión corresponde exclusivamente a crear la rama propuesta y los tres commits locales; aplicar migraciones a un entorno compartido, hacer push, crear/fusionar PR o desplegar son operaciones distintas.

## Autorización posterior y ejecución local

El usuario respondió **«autorizado»** a la solicitud concreta de crear la rama propuesta y los tres commits locales, sin push ni PR. Esta aprobación satisface el gate de Git para esos tres lotes y no amplía el alcance clínico, el calendario ni los entornos de migración.

Se creó `feature/business-performance-pipeline-resilience` desde6e84af8. El lote1 quedó en `207a10a` y el lote2 en `684d9f5`, con sus mensajes propuestos. Antes de cada commit se verificaron la lista exacta de archivos staged, los hashes de su contenido y git diff --cached --check. El briefing permaneció fuera del índice.

Este documento se incorpora al tercer lote autorizado, junto al expediente y sus evidencias. El manifiesto review-package-files.json conserva la instantánea de preparación anterior a la autorización; las actualizaciones documentales posteriores son esta anotación, el enlace de estado en README.md y la normalización de tres espacios finales en resilience-full-tests.xml exigida por el control staged. El XML conserva sus resultados y el fallo histórico; una copia íntegra previa queda fuera del repositorio. Los informes de validación y los hashes de código probado permanecen intactos. El hash del tercer commit se consulta en el historial Git de la rama, evitando una referencia circular dentro de su propio contenido.

La revisión validate-delivery del incremento conserva PASS: el runtime no cambió después de las1079pruebas y la prueba adicional de cancelación. No se repitió la suite al crear commits; se verificó la identidad del contenido. La autorización de Git está ahora explícita en esta sección; los anteriores textos de «sin commits» describen el estado previo de esos informes.
