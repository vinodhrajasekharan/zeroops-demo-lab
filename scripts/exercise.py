#!/usr/bin/env python3
"""Bounded operations against the API in the currently selected azd lab environment."""
import argparse,collections,datetime,json,subprocess,time
from pathlib import Path
from urllib.parse import urlsplit

def env(key):
    return subprocess.check_output(['azd','env','get-value',key],text=True).strip()
def request(url,method='GET',data=None):
    args=['curl','--silent','--show-error','--max-time','10','--output','/dev/null','--write-out','%{http_code}','--request',method,url]
    if data: args+=['--header','Content-Type: application/json','--data',json.dumps(data)]
    started=time.monotonic(); result=subprocess.run(args,text=True,capture_output=True)
    return {'status':int(result.stdout) if result.returncode==0 and result.stdout.isdigit() else 0,
            'duration_ms':round(1000*(time.monotonic()-started)),
            'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
            **({'error':result.stderr.strip()} if result.returncode else {})}
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('operation',choices=['check','fault','reset'])
args=parser.parse_args()
sub=env('AZURE_SUBSCRIPTION_ID'); rg=env('AZURE_RESOURCE_GROUP'); app=env('CONTAINER_APP_NAME')
api=env('CONTAINER_APP_URL').rstrip('/')
fqdn=subprocess.check_output(['az','containerapp','show','--name',app,'--resource-group',rg,'--subscription',sub,'--query','properties.configuration.ingress.fqdn','-o','tsv'],text=True).strip()
assert api=='https://'+fqdn and urlsplit(api).scheme=='https', 'API does not match the selected lab resource; stopping'
if args.operation=='reset':
    print(f'Restart disposable lab {app} in {rg}, subscription {sub}. This clears all in-memory sample carts.')
    if input('Type reset to continue: ')!='reset': raise SystemExit('Canceled')
    revision=subprocess.check_output(['az','containerapp','show','--name',app,'--resource-group',rg,'--subscription',sub,'--query','properties.latestReadyRevisionName','-o','tsv'],text=True).strip()
    assert revision.startswith(app+'--')
    subprocess.run(['az','containerapp','revision','restart','--name',app,'--resource-group',rg,'--subscription',sub,'--revision',revision],check=True)
    raise SystemExit(0)
if args.operation=='check':
    checks={path:request(api+path) for path in ['/health','/api/fooditems']}
    # This is a real user-operation probe; it consumes one retained-buffer allocation.
    checks['cart POST']=request(api+'/api/cart/lab-check/items','POST',{'foodItemId':1,'quantity':1})
    print(json.dumps(checks,indent=2))
    raise SystemExit(0 if all(x['status']==200 for x in checks.values()) else 1)
print(f'Bounded fault workload: {api}\nAt most 90 sequential cart POSTs; stops after three failures.')
if input('Type fault to continue: ')!='fault': raise SystemExit('Canceled')
rows=[]
for number in range(1,91):
    row={'request':number,**request(api+'/api/cart/lab-demo/items','POST',{'foodItemId':1,'quantity':1})};rows.append(row)
    if number%15==0 or row['status']!=200: print(json.dumps(row),flush=True)
    if sum(x['status']!=200 for x in rows)>=3: break
    time.sleep(.25)
folder=Path('measurements');folder.mkdir(exist_ok=True)
file=folder/(datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-fault.json')
file.write_text(json.dumps(rows,indent=2)+'\n')
print('Observed HTTP counts:',dict(collections.Counter(str(x['status']) for x in rows)))
print('Saved:',file)
print('Check actual logs. Workload completion is not proof of a memory fault or restart.')
