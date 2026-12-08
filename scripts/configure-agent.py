#!/usr/bin/env python3
"""Upload portable runbooks and configure a disabled Review-mode response plan."""
import base64,json,subprocess,time
from pathlib import Path

def az(*args):
    return subprocess.check_output(['az',*args],text=True).strip()
def env(key):
    return subprocess.check_output(['azd','env','get-value',key],text=True).strip()
sub=env('AZURE_SUBSCRIPTION_ID'); rg=env('AZURE_RESOURCE_GROUP'); agent=env('SRE_AGENT_NAME')
endpoint=env('SRE_AGENT_ENDPOINT').rstrip('/')
token=az('account','get-access-token','--subscription',sub,'--resource','https://azuresre.dev','--query','accessToken','-o','tsv')
def put(path,body):
    for attempt in range(6):
        # Credentials travel via curl config stdin, never command arguments or a file.
        config='header = "Authorization: Bearer '+token+'"\nheader = "Content-Type: application/json"\n'
        tmp=Path('.azure/agent-body.json'); tmp.write_text(json.dumps(body))
        result=subprocess.run(['curl','--silent','--show-error','--max-time','60','--config','-',
            '--request','PUT','--data-binary','@'+str(tmp),'--output','/dev/null','--write-out','%{http_code}',endpoint+path],
            input=config,text=True,capture_output=True)
        tmp.unlink(missing_ok=True)
        if result.returncode==0 and result.stdout.startswith('2'):
            return
        if attempt==5:
            raise RuntimeError(f'Configuration request failed: {path} HTTP {result.stdout}; retry --configure-only after the agent is ready')
        time.sleep(15)
replacements={'<lab-resource-group>':rg,'<api-app>':env('CONTAINER_APP_NAME'),
 '<frontend-app>':env('FRONTEND_APP_NAME'),'<registry>':env('AZURE_CONTAINER_REGISTRY_NAME'),
 '<workspace-name>':env('LOG_ANALYTICS_WORKSPACE_ID').split('/')[-1]}
workspace_id=env('LOG_ANALYTICS_WORKSPACE_ID')
replacements['<workspace-id>']=az('monitor','log-analytics','workspace','show','--ids',workspace_id,'--subscription',sub,'--query','customerId','-o','tsv')
for path in sorted(Path('knowledge-base').glob('*.md')):
    text=path.read_text()
    for before,after in replacements.items(): text=text.replace(before,after)
    name=path.name.replace('.','-')
    put('/api/v2/extendedAgent/connectors/'+name,{'name':name,'type':'KnowledgeItem','tags':[],
        'properties':{'dataConnectorType':'KnowledgeFile','dataSource':name,'extendedProperties':{
            'displayName':path.name,'fileName':path.name,'fileContent':base64.b64encode(text.encode()).decode(),'contentType':'text/markdown'}}})
    print('Uploaded '+path.name)
body=json.loads(subprocess.check_output(['.venv/bin/python','scripts/yaml-to-api-json.py','sre-config/agents/incident-handler-core.yaml','-'],text=True))
put('/api/v2/extendedAgent/agents/incident-handler',body)
resource=f'/subscriptions/{sub}/resourceGroups/{rg}/providers/Microsoft.App/agents/{agent}'
subprocess.run(['az','rest','--method','PATCH','--url','https://management.azure.com'+resource+'?api-version=2025-05-01-preview',
 '--body',json.dumps({'properties':{'incidentManagementConfiguration':{'type':'AzMonitor','connectionName':'azmonitor'}}}),'-o','none'],check=True)
put('/api/v2/extendedAgent/incidentFilters/grubify-http-errors',{'name':'grubify-http-errors','type':'IncidentFilter','tags':[],
 'properties':{'incidentPlatform':'AzMonitor','priorities':['Sev0','Sev1','Sev2','Sev3','Sev4'],
 'titleContains':'alert-http-5xx-'+env('AZURE_ENV_NAME'),'titleContainsAll':[],'titleContainsAny':[],'titleNotContains':[],
 'handlingAgent':'incident-handler','agentMode':'Review','maxAutomatedInvestigationAttempts':3,
 'mergeEnabled':True,'mergeWindowHours':3,'isEnabled':False}})
print('Incident handler ready; response plan is Review and DISABLED.')
