"""Validate the authorized live development stack with synthetic telemetry only."""
import copy,json,re,subprocess,sys,time
from datetime import UTC,datetime
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from uuid import uuid4

state_path=Path(sys.argv[1]);state=json.loads(state_path.read_text())
api='http://127.0.0.1:8080'
def http(path,payload=None,headers=None):
    data=json.dumps(payload).encode() if payload is not None else None
    req=Request(api+path,data=data,headers={'Content-Type':'application/json',**(headers or {})})
    try:
        with urlopen(req,timeout=10) as response:return response.status,json.load(response),{key.lower():value for key,value in response.headers.items()}
    except HTTPError as response:return response.code,json.load(response),{key.lower():value for key,value in response.headers.items()}

for _ in range(20):
    try:
        status,body,_=http('/status')
        if status==200 and body.get('database')=='connected':break
    except (URLError,TimeoutError):pass
    time.sleep(.5)
else:raise RuntimeError('Updated local backend is not ready')
assert http('/health')[0]==200
status,credential,_=http('/auth/tokens',{'actor_id':'00000000-0000-4000-8000-000000000456','role':'technology'})
assert status==201
headers={'Authorization':'Bearer '+credential['access_token']}
status,context,_=http('/telemetry/context',{'clinicId':None},headers)
assert status==200
headers['X-Telemetry-Context']=context['contextToken']
events=[]
for index in range(5):
    event={'eventId':str(uuid4()),'timestamp':datetime.now(UTC).isoformat(),'sessionId':context['sessionId'],
           'userId':context['userId'],'event_type':'navigation_viewed','schemaVersion':'1.3.0','requestId':None,
           'properties':{'jurisdiction':None,'environment':'development','view':'management'}}
    if index==4:
        event['event_type']='frontend_timing_measured'
        event['properties'].update(metric='cls',value=0.125)
    events.append(event)
invalid=copy.deepcopy(events[0]);invalid['eventId']=str(uuid4());invalid['properties']['password']='synthetic-private-marker'
status,receipt,response_headers=http('/telemetry/events',{'events':events+[None,invalid]},headers)
assert status==200 and receipt=={'received':7}
assert response_headers.get('cache-control')=='no-store'
def sql(query):
    result=subprocess.run(['podman','exec',state['db'],'sh','-c','exec psql -X -U "$POSTGRES_USER" -d "$POSTGRES_DB" -t -A -v ON_ERROR_STOP=1 -c "$1"','sh',query],capture_output=True,text=True,check=True)
    return result.stdout.strip()
ids=[item['eventId'] for item in events]
quoted=','.join("'"+item+"'" for item in ids)
rows=json.loads(sql(f"SELECT json_agg(json_build_object('eventId',tags->>'eventId','event_type',event_type,'service',service,'level',level,'value',value,'message',message,'tags',tags)) FROM telemetry_events WHERE tags->>'eventId' IN ({quoted})"))
assert len(rows)==5 and {row['eventId'] for row in rows}==set(ids)
assert all(row['service']=='backoffice' and row['level']=='info' and row['message'] is None for row in rows)
assert all(not {'userId','sessionId','password','requestId'}&row['tags'].keys() for row in rows)
assert next(row['value'] for row in rows if row['event_type']=='frontend_timing_measured')==0.125
assert sql(f"SELECT count(*) FROM telemetry_events WHERE tags->>'eventId'='{invalid['eventId']}'")=='0'
status,_,_=http('/telemetry/events',{'events':{}},headers);assert status==422
status,_,_=http('/telemetry/events',{'events':[events[0]]});assert status==401
for table,before in state['business_table_counts'].items():
    assert re.fullmatch('[a-z_]+',table)
    assert int(sql(f'SELECT count(*) FROM public."{table}"'))==before
containers={}
for suffix,before_id in state['preexisting_container_ids'].items():
    data=json.loads(subprocess.check_output(['podman','inspect',state['project']+'-'+suffix+'-1'],text=True))[0]
    assert data['Id']==before_id and data['State']['Status']=='running'
    containers[suffix]='unchanged/running'
backend=json.loads(subprocess.check_output(['podman','inspect',state['backend']],text=True))[0]
assert backend['Image']==state['new_backend_image'] and backend['Id']!=state['old_backend_id']
assert backend['State']['Status']=='running'
for url in ['http://127.0.0.1:3000','http://127.0.0.1:3001/next']:
    with urlopen(url,timeout=10) as response:assert response.status==200
summary={'health':200,'database_status':200,'migration':'0014_telemetry_events','context':200,'mixed_batch_http':200,'receipt':receipt,'stored_valid_events':5,'rejected_events':2,'invalid_envelope':422,'missing_auth':401,'business_table_counts_preserved':True,'other_services':containers,'backend_health':backend['State'].get('Health',{}).get('Status'),'website':200,'backoffice':200,'private_backup':state['backup'],'volume':state['volume'],'event_ids':ids}
state.update(activation_smoke=summary,new_backend_id=backend['Id'])
state_path.write_text(json.dumps(state,indent=2));state_path.chmod(0o600)
print(json.dumps({key:value for key,value in summary.items() if key!='event_ids'}))
