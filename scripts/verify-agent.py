#!/usr/bin/env python3
"""Verify the demo data-plane configuration without displaying tokens or file contents."""
import json
import os
import subprocess

endpoint = os.environ['SRE_LAB_ENDPOINT'].rstrip('/')
token = os.environ['SRE_LAB_TOKEN']
def read(path):
    # Feed authorization through stdin config so it does not appear in process arguments.
    reply = subprocess.run(['curl','--fail','--silent','--show-error','--max-time','30',
                            '--config','-',endpoint+path],
        input='header = "Authorization: Bearer '+token+'"\n', text=True,capture_output=True,check=True)
    value=json.loads(reply.stdout)
    return value if isinstance(value,list) else value.get('value',value.get('values',[]))
knowledge=read('/api/v2/extendedAgent/connectors')
files=[x for x in knowledge if x.get('properties',{}).get('dataConnectorType','').startswith('Knowledge')]
agents=read('/api/v2/extendedAgent/agents')
plans=read('/api/v2/extendedAgent/incidentFilters')
tasks=read('/api/v2/extendedAgent/scheduledtasks')
plan=next(x for x in plans if x.get('name')=='grubify-http-errors')
props=plan['properties']
assert len(files)>=3, 'Expected three knowledge sources'
assert any(x.get('name')=='incident-handler' for x in agents), 'Missing incident handler'
assert props['agentMode']=='Review', 'Response plan must use Review'
assert props['isEnabled'] is False, 'Automatic plan must be disabled for manual demo'
assert not tasks, 'Unexpected scheduled tasks'
print(json.dumps({'knowledge_sources':[x['name'] for x in files],
                  'agents':[x['name'] for x in agents],
                  'response_plan':{'name':plan['name'],'mode':props['agentMode'],'enabled':props['isEnabled']},
                  'scheduled_tasks':len(tasks)}, indent=2))
