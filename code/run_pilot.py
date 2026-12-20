#!/usr/bin/env python3
"""Exploratory tandem-queue model. HMAC checks are real Python operations;
service durations are assumed, never measured. No wireless or clinical claims."""
import csv, heapq, hmac, hashlib, random, math, statistics, collections
from pathlib import Path
OUT=Path(__file__).resolve().parent
WINDOW=30.; HORIZON=30.75; RADIO=0.005; BUFFER=24
MED_CPU=0.003; FB_CPU=0.003; SESSION_CPU=0.020
KEY=b'public reproducibility test key only'
SEEDS=range(1001,1031)
def arrivals(r,rate):
 t=0.
 while True:
  t+=r.expovariate(rate)
  if t>=WINDOW:return
  yield t
def trace(seed,load,demand):
 # Separate RNG streams preserve all exogenous inputs across scheduling policies.
 rates={'emergency':12,'routine':75 if load=='low' else 220,'invalid_med':6,'valid_fb':8,'invalid_fb':6,'session':8 if demand=='low' else 48}
 events=[]
 for j,(kind,rate) in enumerate(rates.items()):
  for i,t in enumerate(arrivals(random.Random(seed*31+j),rate)):
   msg=f'{seed}|{kind}|{i}'
   events.append((t,kind,msg))
 return sorted(events)
def run(seed,load,demand,policy,events):
 q=[];waiting=[];cpu=collections.deque();rows={};busy_radio=busy_cpu=False;index=0
 def push(t,event,m):
  nonlocal index
  index+=1;heapq.heappush(q,(t,index,event,m))
 def start_radio(t):
  nonlocal busy_radio
  if waiting:
   _,_,m=heapq.heappop(waiting);busy_radio=True;push(t+RADIO,'rx',m)
  else:busy_radio=False
 def start_cpu(t):
  nonlocal busy_cpu
  if cpu:
   m=cpu.popleft();k=rows[m]['kind'];dur=SESSION_CPU if k=='session' else FB_CPU if k.endswith('_fb') else MED_CPU
   busy_cpu=True;push(t+dur,'verdict',m)
  else:busy_cpu=False
 def present(m,t):
  rows[m]['presented']=t;cpu.append(m)
  if not busy_cpu:start_cpu(t)
 for t,k,m in events:
  rows[m]={'kind':k,'gen':t,'rx':None,'presented':None,'decision':None,'accepted':None,'dropped':False}
  push(t,'source',m)
 while q:
  t,seq,event,m=heapq.heappop(q)
  if t>HORIZON:break
  a=rows[m];k=a['kind']
  if event=='source':
   if k=='session' or k.endswith('_fb'):present(m,t);continue
   if len(waiting)>=BUFFER:a['dropped']=True;continue
   heapq.heappush(waiting,(0 if policy=='priority' and k=='emergency' else 1,seq,m))
   if not busy_radio:start_radio(t)
  elif event=='rx':
   a['rx']=t;present(m,t);start_radio(t)
  elif event=='verdict':
   a['decision']=t
   if k!='session':
    b=m.encode();tag=hmac.digest(KEY,b,'sha256')
    if k.startswith('invalid'):tag=bytes([tag[0]^1])+tag[1:]
    a['accepted']=hmac.compare_digest(tag,hmac.digest(KEY,b,'sha256'))
   start_cpu(t)
 ratio=lambda a,b:100*a/b if b else math.nan
 record={'seed':seed,'load':load,'auth_demand':demand,'policy':policy}
 for k,deadline in [('emergency',.15),('routine',.75)]:
  cohort=[a for a in rows.values() if a['kind']==k];G=len(cohort)
  R=sum(a['rx'] is not None for a in cohort)
  D=sum(a['rx'] is not None and a['rx']<=a['gen']+deadline for a in cohort)
  T=sum(a['accepted'] is True and a['decision']<=a['gen']+deadline for a in cohort)
  assert 0<=T<=D<=R<=G
  assert G==(G-R)+(R-D)+(D-T)+T
  for name,val in [('G',G),('R',R),('D',D),('T',T),('PDR',ratio(R,G)),('DDR',ratio(D,G)),('TADR',ratio(T,G)),('L',ratio(D-T,G))]:record[k+'_'+name]=val
 for k,metric,expect in [('invalid_med','UMAR',True),('valid_fb','VFAR',True),('invalid_fb','IFRR',False)]:
  cohort=[a for a in rows.values() if a['kind']==k and a['presented'] is not None]
  N=len(cohort);A=sum(a['accepted'] is True for a in cohort);R=sum(a['accepted'] is False for a in cohort);U=N-A-R
  assert U>=0
  record.update({metric:ratio(A if expect else R,N),metric+'_N':N,metric+'_accepted':A,metric+'_rejected':R,metric+'_pending':U})
  if metric=='UMAR':record['UMAR_upper']=ratio(A+U,N)
 if seed==1001: # full trace in one independent block for each condition
  trace_name=f'trace_{load}_{demand}_{policy}.csv'
  with (OUT/trace_name).open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=['id',*next(iter(rows.values()))]);w.writeheader();w.writerows({'id':m,**a} for m,a in rows.items())
 return record
def write(path,rows):
 with path.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
 allrows=[]
 for s in SEEDS:
  for l in ['low','high']:
   for d in ['low','high']:
    t=trace(s,l,d)
    for p in ['fifo','priority']:allrows.append(run(s,l,d,p,t))
 write(OUT/'run_metrics.csv',allrows)
 means=[]
 for l in ['low','high']:
  for d in ['low','high']:
   for p in ['fifo','priority']:
    a=[r for r in allrows if (r['load'],r['auth_demand'],r['policy'])==(l,d,p)]
    row={'load':l,'auth_demand':d,'policy':p,'n':len(a)}
    for k in ['emergency_DDR','emergency_TADR','routine_DDR','routine_TADR','UMAR','UMAR_upper','VFAR','IFRR']:
     row[k]=round(statistics.mean(r[k] for r in a),4)
    means.append(row)
 write(OUT/'summary.csv',means)
 paired=[]
 for l in ['low','high']:
  for d in ['low','high']:
   x={s:{r['policy']:r for r in allrows if (r['seed'],r['load'],r['auth_demand'])==(s,l,d)} for s in SEEDS}
   for k in ['emergency_DDR','emergency_TADR','routine_TADR','emergency_L']:
    delta=[x[s]['priority'][k]-x[s]['fifo'][k] for s in SEEDS];rng=random.Random(812)
    boot=sorted(statistics.mean(rng.choices(delta,k=len(delta))) for _ in range(5000))
    paired.append({'load':l,'auth_demand':d,'outcome':k,'n':len(delta),'gain_pp':round(statistics.mean(delta),4),'boot_CI_low':round(boot[124],4),'boot_CI_high':round(boot[4874],4)})
   for s in SEEDS:
    a,b=x[s]['fifo'],x[s]['priority'];assert math.isclose(b['emergency_TADR']-a['emergency_TADR'],(b['emergency_DDR']-a['emergency_DDR'])-(b['emergency_L']-a['emergency_L']),abs_tol=1e-8)
 write(OUT/'paired_effects.csv',paired)
 print('PASS',len(allrows),'runs; nested counts, loss decomposition, decision partition and matched difference identity')
if __name__=='__main__':main()
