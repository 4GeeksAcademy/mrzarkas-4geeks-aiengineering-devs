# Evidencia de discovery — 2026-12-09

Registro histórico de la primera ejecución, anterior a implementar. Estado vigente: [implementation-status.md](implementation-status.md). El harness no persistente archivado abajo reproduce el SHA baseline, no el receptor persistente actual. No cambiar de rama ni restaurar archivos automáticamente para ejecutarlo.

Rama `feature/telemetryEventStorage`; baseline `5b7f17b90b9437cb40fa9ac2a5d1cc8f087952d1`. Sólo discovery/SDD. Registro observado de esta sesión, no evidencia histórica de implementación. No lectura/modificación de .env ni acceso a DB compartida. No PHI real, ni valores de secretos en el expediente.

## Git y contratos

Comandos ejecutados: `git status --short --branch`, `git branch -vv`, `git diff --stat`, `git diff --cached --stat`, `git remote -v`, `git fetch origin`, `git rev-parse main origin/main`, `git rev-list --left-right --count main...origin/main`, `git log --oneline main --grep=telemetry -i`, `git merge-base --is-ancestor` para ambas ramas anteriores, diffs por ruta, búsqueda de rama almacenamiento local/remota, `git pull --ff-only origin main`, `git switch -c feature/telemetryEventStorage`, `git rev-parse HEAD`.

Resultado: status inicial limpio; main=origin/main=baseline, divergencia0/0; tips diseño/captura son ancestros, componentes presentes. Pull exit 0 Already up to date; switch exit 0 rama creada. Fetch inicial sandbox exit 255 por FETCH_HEAD, repetición autorizada exit 0. Sin merge/cherry-pick/commit/push ni cambios main. Detalles en discovery.

Python JSON comparó `docs/telemetry/event-schemas.json` con `services/central-api/app/telemetry/event-contract.json` y `uis/backoffice/operational-incidents/telemetry/event-contract.json`: copies equal True; version 1.3.0;39 tipos. `baseline-manifest.json` registra hashes SHA-256 de archivos tracked de ambos frontends y modelo/contratos. No usar ese archivo como evidencia de privilegios o privacidad runtime.

## Tests de baseline ejecutados

Python:78 passed in 1.36s, exit 0, ningún skip. Se ejecutó desde /private/tmp, sin pytest cache y deshabilitando lectura de env antes de importar app:

```python
# Ejecutar con services/central-api/.venv/bin/python desde /private/tmp.
import os, sys
from pathlib import Path
root = Path('/Users/arkaitz.bregel/personales/4geeks/4geeks-aiengineering')
sys.path.insert(0, str(root / 'services/central-api'))
os.environ.update(APP_ENVIRONMENT='test', DATABASE_URL='', RAG_ENABLED='false')
from app.core.config import Settings
Settings.model_config['env_file'] = None
import pytest
raise SystemExit(pytest.main([
    '-q', '-p', 'no:cacheprovider',
    str(root / 'services/central-api/tests/test_telemetry.py'),
    str(root / 'services/central-api/tests/test_telemetry_context.py'),
]))
```

Node: `node --test uis/backoffice/operational-incidents/telemetry/tests/*.test.mjs`, desde raíz. Exit0:75 tests/75 pass,0 fail/skip/cancelled, duración 828.18925ms. Cubre validación estricta, cola, retries, ACK inválido, lifecycle, contrato y métricas. No es prueba PostgreSQL.

Versiones instaladas observadas con importlib.metadata: Python 3.12.11; FastAPI 0.141.1; Pydantic 2.13.5; SQLAlchemy 2.1.1; asyncpg 0.31.0; Alembic 1.20.0; pytest 8.4.2; httpx 0.28.1. Lock coincide para esos paquetes. No se instalaron dependencias.

## Smoke HTTP real del módulo existente

Comando final ejecutado (exit 0), desde /private/tmp:

```sh
/Users/arkaitz.bregel/personales/4geeks/4geeks-aiengineering/services/central-api/.venv/bin/python /private/tmp/hc-telemetry-preflight.py
```

Resultado observado, sin identidades ni credenciales:

```json
{"connected":true,"statuses":[{"path":"/telemetry/context","status":200},{"path":"/telemetry/events","status":200}],"receipts":[{"status":200,"receipt":{"received":2}}],"counters":{"rejected":0,"discarded":0,"received":2,"retries":0,"diagnosticRejected":0,"diagnosticDiscarded":0,"diagnosticReceived":0,"pending":0,"inFlight":0,"diagnosticPending":0,"diagnosticInFlight":0},"database":"disabled","browser":"not exercised"}
```

`loopback server stopped: True`. El servicio JS real captura session_started y navigation_viewed, valida y envía fetch real a la API existente. Config runtime sólo en harness: application management del enum, test, endpoint loopback aleatorio. No modifica config/frontend ni usa CORS como prueba (Node no aplica política browser). DB y lifespan deshabilitados intencionalmente, por lo que no prueba tareas de startup ni productores clínicos.

Primer intento de socket: exit 1 PermissionError del sandbox; repetición autorizada. Primera aserción del harness usó application backoffice, fuera del enum: exit 1, módulo rechazó ese evento y envió diagnóstico correctamente. Corrección exclusiva del harness a management, sin cambio producto, produjo el resultado final. No se omiten esas ejecuciones fallidas ni se cuentan como fallo reparado de producto.

## Harness reproducible completo

Guardar el siguiente código en un archivo temporal, adaptar sólo ruta root si cambia checkout y ejecutar con el virtualenv existente. Puede requerir autorización de loopback del sandbox. No crear datos de negocio ni leer .env. No importar este harness en el backend.

```python
import os, sys, json, secrets, socket, threading, subprocess, time
from pathlib import Path
root = Path('/Users/arkaitz.bregel/personales/4geeks/4geeks-aiengineering')
sys.path.insert(0, str(root / 'services/central-api'))
os.environ.update(APP_ENVIRONMENT='test', DATABASE_URL='', RAG_ENABLED='false')
from app.core.config import Settings
Settings.model_config['env_file'] = None
from pydantic import SecretStr
from app.auth import security
from app.auth.security import create_access_token
from app.telemetry import router
from uuid import UUID
settings = Settings(_env_file=None, app_environment='test', database_url=None,
                    telemetry_enabled=True, telemetry_processing_region='US',
                    jwt_secret_key=SecretStr(secrets.token_hex(32)),
                    **{k: SecretStr(secrets.token_hex(32)) for k in [
                        'telemetry_user_key', 'telemetry_subject_key',
                        'telemetry_clinic_key', 'telemetry_context_key']})
router.get_settings = lambda: settings
security.get_settings = lambda: settings
from app.main import app
import uvicorn
sock = socket.socket(); sock.bind(('127.0.0.1', 0)); sock.listen(128)
port = sock.getsockname()[1]
server = uvicorn.Server(uvicorn.Config(app, log_level='critical', access_log=False, lifespan='off'))
thread = threading.Thread(target=server.run, kwargs={'sockets': [sock]}, daemon=True)
thread.start()
for _ in range(100):
    if server.started: break
    time.sleep(.01)
assert server.started
script = '''
import fs from 'node:fs';import {pathToFileURL} from 'node:url';
const args=JSON.parse(fs.readFileSync(0,'utf8'));
const {createTelemetryService}=await import(pathToFileURL(args.root+'/uis/backoffice/operational-incidents/telemetry/telemetry-service.js'));
const contract=JSON.parse(fs.readFileSync(args.root+'/docs/telemetry/event-schemas.json','utf8'));
const receipts=[],statuses=[];
const service=createTelemetryService({contract,config:{enabled:true,endpoint:args.url+'/telemetry/events',environment:'test',application:'management'},documentTarget:null,windowTarget:null,fetcher:async(url,options)=>{const response=await fetch(url,options);statuses.push({path:new URL(url).pathname,status:response.status});if(url.endsWith('/events'))receipts.push({status:response.status,receipt:await response.clone().json()});return response;}});
const connected=await service.connect(args.url,args.token);
if(connected){service.navigate('management');await service.flush();}
const counters=service.diagnostics();service.destroy();
console.log(JSON.stringify({connected,statuses,receipts,counters,database:'disabled',browser:'not exercised'}));
if(!connected||receipts.length!==1||receipts[0].status!==200||receipts[0].receipt.received!==2||counters.received!==2||counters.retries!==0)process.exitCode=1;
'''
token = create_access_token(UUID('00000000-0000-4000-8000-000000000001'), 'technology')
try:
    result = subprocess.run(['node', '--input-type=module', '-e', script],
                            input=json.dumps({'root': str(root), 'url': f'http://127.0.0.1:{port}', 'token': token}),
                            text=True, capture_output=True, timeout=20)
    print(result.stdout.strip())
    if result.stderr: print(result.stderr.replace(token, '[REDACTED]')[:1500])
finally:
    server.should_exit = True; thread.join(timeout=5)
print('loopback server stopped:', not thread.is_alive())
raise SystemExit(result.returncode)
```

## Pendiente y estados

- IMPLEMENTED: receptor/captura previos en baseline, no nuevo almacenamiento.
- TESTED:78 tests Python baseline+75 Node y smoke loopback, sin sumarlos a suites históricas de otro alcance.
- VERIFIED: baseline/rama/componentes/paridad y ACK 200 del módulo; decisiones TypeAdapter/ACK autorizadas por respuesta del desarrollador.
- NOT_IMPLEMENTED / NOT_RUN: tabla nueva, bulk insert, migración, tests almacenamiento y PostgreSQL real/E2E inventario/regresión completa.
- Condiciones abiertas: autorización SDD/sinks/protected implementation, entorno PostgreSQL aislado y revisión de permisos; Cumplimiento/Gobierno del Dato para datos personales/retención/transferencias/activación real.

La solicitud inicial sólo exige discovery/SDD. No ejecutar los tests de la futura implementación ni consultar base compartida es una delimitación de fase, no un PASS funcional. Evidencia visual de Chrome/Next no disponible en esta entrega; smoke Node no se etiqueta como navegación real.

## Comprobaciones documentales observadas

DOC-001 ejecutado mediante Python3:9 archivos de entrega,23 requisitos con cobertura diseñada,18 tareas con sus ocho campos y preflight antes de implementación; enlaces locales válidos y code fences cerrados. Se verificaron140 archivos del manifiesto contra SHA-256 del checkout y `git show main:<ruta>`; ninguno cambió. Exit0; lista de errores vacía. El manifiesto incluye ambos frontends y modelos/contratos seleccionados.

Git final observado: único cambio sin seguimiento `docs/specs/telemetry-event-storage/`; staged/unstaged tracked vacíos. HEAD/main/origin/main conservan el SHA baseline. No se hicieron commits ni publicaciones. Se revisa contenido de archivos sin seguimiento explícitamente, ya que no aparece en git diff normal. La revisión de entrega distingue cumplimiento de esta fase documental de los criterios funcionales futuros todavía sin implementar.
