"""Create only a new, loopback-only, tmpfs synthetic PostgreSQL validation container."""
import json, os, secrets, subprocess, sys, tempfile, time
from pathlib import Path

def command(*args, **kwargs):
    return subprocess.run(['podman', *args], text=True, capture_output=True, check=True, **kwargs).stdout.strip()

if len(sys.argv) == 2:
    name = sys.argv[1]
    assert name.startswith('hc-telemetry-storage-')
    metadata = json.loads(command('inspect', name))[0]
    assert metadata['Config']['Labels']['io.healthcore.telemetry-validation'] == 'true'
    password = next(value.split('=', 1)[1] for value in metadata['Config']['Env'] if value.startswith('POSTGRES_PASSWORD='))
else:
    name = 'hc-telemetry-storage-' + secrets.token_hex(5)
    password = secrets.token_urlsafe(40)
    env = dict(os.environ, POSTGRES_PASSWORD=password)
    command('run', '-d', '--rm', '--name', name, '--label', 'io.healthcore.telemetry-validation=true',
            '--memory=384m', '--tmpfs', '/var/lib/postgresql/data:rw,size=256m',
            '-e', 'POSTGRES_PASSWORD', '-e', 'POSTGRES_DB=telemetry_validation',
            '-p', '127.0.0.1::5432', '--pull=never', 'docker.io/library/postgres:16-alpine',
            'postgres', '-c', 'max_connections=40', '-c', 'shared_buffers=32MB', env=env)
for _ in range(50):
    ready = subprocess.run(['podman', 'exec', name, 'pg_isready', '-h', '127.0.0.1', '-U', 'postgres'], capture_output=True)
    if ready.returncode == 0: break
    time.sleep(.2)
else:
    raise RuntimeError('Isolated PostgreSQL did not become ready')
for database in ('inventory_validation_storage', 'telemetry_storage_upgrade', 'orchestration_validation'):
    command('exec', name, 'psql', '-U', 'postgres', '-d', 'telemetry_validation', '-v', 'ON_ERROR_STOP=1',
            '-c', 'CREATE DATABASE ' + database)
port = int(command('port', name, '5432/tcp').rsplit(':', 1)[1])
path = Path(tempfile.mkdtemp(prefix='hc-telemetry-storage-state-')) / 'connection.json'
path.write_text(json.dumps({'container': name, 'port': port, 'password': password}))
path.chmod(0o600)
print(json.dumps({'container': name, 'state_file': str(path), 'port': port, 'storage': 'new tmpfs only', 'existing_volumes': 'not mounted'}))
