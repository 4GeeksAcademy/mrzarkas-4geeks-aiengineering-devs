# HC-RAG-COMPLIANCE-001 — Autorización de alcance educativo

Fecha: 2026-11-28. Tipo: Educational Scope Authorization.
Emisor: responsable del proyecto educativo, mediante instrucción del usuario.
Estado: **APROBADA exclusivamente para desarrollo y evaluación educativa**.

## Decisión y precedencia

Claire Whitfield es un personaje ficticio del escenario HealthCore. No existe
una revisión externa real emitida por ella. La presente decisión interna es
la evidencia autorizada para el criterio educativo de RAG-T00-05; no es
certificación HIPAA/UK GDPR, contrato con proveedores, aprobación clínica,
piloto ni producción. No se inventa una revisión histórica.

La instrucción del responsable adapta el requisito de revisión del escenario
ficticio a este ejercicio. CONTEXT, AGENTS, Memory Bank y Rules permanecen
intactos. Los gates de admisión, seguridad, proveedores y validación continúan
vigentes; sólo cambia la evidencia de autorización para este alcance.
La autorización previa de implementación por fases y modificaciones concretas
de dependencias/configuración/API/permisos/UI sigue vigente.

## Alcance y restricciones

Se autorizan desarrollo RAG, fragmentación, embeddings, Qdrant, recuperación,
generación, integración con la API central/backoffice existentes y pruebas
unitarias, de integración y evaluación. Único corpus permitido: cuatro
originales de 4Geeks, sin modificaciones:

- `healthcore-insurance-coverage.es.md`
- `healthcore-appointment-policy.es.md`
- `healthcore-referral-process.es.md`
- `healthcore-new-patient-checklist.es.md`

No se admiten PHI, registros clínicos/historiales, datos identificativos,
diagnósticos asociados a pacientes, identificadores ni simulaciones con
apariencia de registros reales. No historial conversacional persistente,
integración EHR, diagnóstico/recomendación médica, uso asistencial real,
proveedores no identificados, ampliación de corpus ni cambios de políticas.
No commits/push/PR/despliegue ni borrado de colecciones/volúmenes autorizados.

Se requieren validación previa del corpus, admisión restrictiva de preguntas,
protección de secretos, autenticación/autorización existentes, errores seguros,
logs sin contenido, defensas frente a injection y respuestas apoyadas sólo en
las fuentes. La detección de datos sensibles no se presenta como infalible.

## Proveedores y configuración identificados

Fuente única: `.env` raíz existente, leído privadamente con dotenv.

| Campo | Evidencia observada |
| --- | --- |
| Servicio/gateway | `llm.4geeks.ai`, LiteLLM API 1.108.12; OpenAPI público y rutas `/models`, `/embeddings`, `/chat/completions`, `/model/info` verificados. |
| EMBEDDING_MODEL | `madrid-spain/openrouter/perplexity/pplx-embed-v1-0.6b` |
| LLM_MODEL | `madrid-spain/opnerouter/openai/gpt-6-luna` |
| Endpoint/credencial | LLM_API_URL y LLM_API_KEY presentes/no vacíos; URL HTTP(S) absoluta sin user-info/query/fragment. No se copia la clave. |

Los IDs se registran exactamente como están configurados, sin corregir el
segmento `opnerouter`, introducir alias, sustituir modelos o crear credenciales
paralelas. IDs distintos comprobados. Los nombres dentro de los IDs sugieren
rutas/modelos; no acreditan por sí solos proveedores downstream, ubicación de
procesamiento, acceso efectivo, certificaciones ni retención.

Condiciones de tratamiento y retención: no verificadas aún para el gateway ni
sus posibles proveedores downstream. No se afirma zero-retention, no-training,
residencia UE/US/UK, acuerdo de tratamiento o garantía regulatoria. La
autorización permite documentar esta limitación y evaluar su impacto sobre
contenido educativo exclusivamente; jamás habilita PHI. Los destinos técnicos
de las llamadas deben permanecer identificados y no derivar de preguntas.

Las llamadas autenticadas a `/models`, `/embeddings` y `/chat/completions`
respondieron HTTP 200 con los dos IDs exactos. Embedding educativo: dimensión
1024, vector finito/no nulo. Generación educativa: respuesta no vacía. El
modelo generativo publica `litellm_provider=openrouter`; el upstream concreto
del embedding no se acredita en `/model/info`. Los IDs identifican los modelos
configurados, sin afirmar residencia o certificación del upstream.
Metadatos de límites máximos ausentes/null: no se inventan. Métrica, umbral,
budgets y límites operativos deben verificarse/medirse en sus fases.
Esta autorización no sustituye las pruebas de implementación.

## Trazabilidad y estado de gates

Esta decisión aporta evidencia para RAG-REQ-001/014/025/028/031/038/041/043/
044/045/048/049/055/056/057/060 y sus pruebas correspondientes. Las
aceptaciones técnicas y de seguridad siguen requiriendo tests/inspección.
El mapa de acceso autorizado sigue admin, technology y responsibleArea de
patientAccess, preservando los demás permisos.

Admisión de corpus y configuración: cuatro fuentes coincidentes con los
hashes de spec §7, sólo políticas educativas revisadas; cuatro variables
exactas presentes, modelos distintos, sin exposición de secretos.

RAG-T00-05: **PASS para el gate educativo**, con dependencias de discovery
verificadas, proveedor identificado, modelos accesibles, corpus admitido y
alcance/permisos aprobados. G00: **PASS para avanzar a F01**. Los controles
de implementación de configuración/admisión/auth/Qdrant y sus pruebas siguen
pendientes en sus tareas. F02–F09 conservan sus propias validaciones y
limitaciones. No se confunde autorización con ejecución.

La fuente verificable es el texto adjunto por el usuario en esta sesión,
titulado «HealthCore — RAG-T00-05: Compliance Review & Educational Scope
Authorization». Su digest y comprobaciones de ejecución se registran en
[implementation-status.md](implementation-status.md). Las autorizaciones
internas no se presentan como decisiones de una persona externa real.
