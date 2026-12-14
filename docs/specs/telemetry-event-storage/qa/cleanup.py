"""Stop only resources created and labelled by this synthetic validation."""
import json, subprocess, sys
from pathlib import Path
for path in sys.argv[1:]:
    state=json.loads(Path(path).read_text())
    names=list(state.get('e2e_containers',{}).values())+[state['container']]
    for name in names:
        result=subprocess.run(['podman','inspect',name],capture_output=True,text=True)
        if result.returncode:continue
        metadata=json.loads(result.stdout)[0]
        assert metadata['Config']['Labels']['io.healthcore.telemetry-validation']=='true'
        assert name.startswith(('hc-tel-storage-','hc-telemetry-storage-'))
        subprocess.run(['podman','stop','--time','3',name],capture_output=True,check=True)
        print('Stopped temporary resource:',name)
    if state.get('e2e_network'):
        network=json.loads(subprocess.check_output(['podman','network','inspect',state['e2e_network']],text=True))[0]
        assert network['labels']['io.healthcore.telemetry-validation']=='true'
        subprocess.run(['podman','network','rm',state['e2e_network']],capture_output=True,check=True)
        print('Removed temporary network:',state['e2e_network'])
