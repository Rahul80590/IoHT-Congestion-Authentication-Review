import model as m, random, math, hashlib, csv, sys
from statistics import mean
from pathlib import Path
out=Path(__file__).resolve().parent
runs=[]; pairs=[]; summary=[]
metrics=['emergency_DDR','emergency_TADR','emergency_L','routine_TADR']
def interval(ds):
 rng=random.Random(812)
 samples=sorted(sum(rng.choices(ds,k=len(ds)))/len(ds) for _ in range(5000))
 def quant(p):
  x=p*(len(samples)-1);i=int(x)
  return samples[i]+(x-i)*(samples[i+1]-samples[i])
 return quant(.025),quant(.975)
for demand,jobs in [('low',8),('mid',16),('high',48)]:
 start=len(runs)
 for seed in range(2001,2031):
  events=tuple(m.trace(seed,'high',demand))
  digest=hashlib.sha256(repr(events).encode()).hexdigest()
  for capacity in [200,250]:
   m.RADIO=1/capacity
   row=m.run(seed,'high',demand,'fifo',events)
   runs.append(dict(capacity=capacity,jobs=jobs,trace_hash=digest,**row))
  a,b=runs[-2:]
  for k in ['emergency_G','routine_G','trace_hash']:assert a[k]==b[k]
  diff={k:b[k]-a[k] for k in metrics}
  assert abs(diff[metrics[1]]-diff[metrics[0]]+diff[metrics[2]])<1e-9
  pairs.append(dict(jobs=jobs,seed=seed,reversal=int(diff[metrics[0]]>0 and diff[metrics[1]]<0),**diff))
 for k in metrics:
  ds=[r[k] for r in pairs[-30:]]
  lo,hi=interval(ds)
  summary.append(dict(jobs=jobs,outcome=k,mean200=mean(r[k] for r in runs[start::2]),mean250=mean(r[k] for r in runs[start+1::2]),change_pp=mean(ds),lower=lo,upper=hi,reversal_pairs=sum(r['reversal'] for r in pairs[-30:])))
for name,rows in [('runs',runs),('pairs',pairs),('summary',summary)]:m.write(out/(name+'.csv'),rows)
print('PASS',len(runs),len(pairs))
