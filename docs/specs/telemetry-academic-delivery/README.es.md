# HealthCore — entrega académica de telemetría

Se entregan los cuatro ejercicios: plan, captura, almacenamiento y reporte técnico.
Las fuentes originales ejercicio01–04.md permanecen intactas. Este expediente
identifica las equivalencias de proyecto y no atribuye aceptación al docente.
Quedan fuera el pipeline de negocio, sus tablas/endpoints y Prefect.

Los cuatro títulos y descripciones de PR están en README.md y pull-requests/.
La entrega es secuencial contra main: las ramas posteriores llevan sus dependencias;
revisar/fusionar primero las anteriores. No se fusiona automáticamente. delivery.json
recoge archivos, commits, ramas y enlaces. Almacenamiento ya tenía PR2/3 fusionados;
la etapa actual aporta evidencia de la remediación y no inventa una entrega anterior.

En evidence/ hay captura real de navegador, filas/esquema SQL, lote mixto, muestra
del reporte técnico y resultados aislados. Los suministros son sintéticos y las
operaciones se ejecutan mediante la aplicación. Nunca hay datos de pacientes.
No publicar claves, JWT, archivos de estado ni dumps. deviations.md explica los
cambios frente a Supabase, rutas, validación, transporte y etapas. No se implementan
los extras opcionales de métrica agregada de login y dashboard técnico.

Ejecutar qa/start_database.py y qa/run_validation.py <estado-privado> --full con
el entorno Python congelado. Sólo PostgreSQL temporal etiquetado/tmpfs, sin volumen
previo ni datos reales. qa/live_validation.py --browser añade Next/Chrome/API/SQL
reales temporales; requiere Node24 y módulos nativos congelados. La aceptación
académica corresponde al docente; un PR enviado no equivale a una nota aprobada.
