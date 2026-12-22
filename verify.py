import csv,hashlib,math
from pathlib import Path
root=Path(__file__).resolve().parent
def read(f):
 with open(root/f) as stream:return list(csv.DictReader(stream))
runs=read('runs.csv')
assert len(runs)==180 and len(read('pairs.csv'))==90
assert len(set((r['seed'],r['capacity'],r['jobs']) for r in runs))==180
for a,b in zip(runs[::2],runs[1::2]):
 assert a['trace_hash']==b['trace_hash'] and a['seed']==b['seed']
 for r in (a,b):
  g,d,t=map(lambda x:int(r['emergency_'+x]),'GDT')
  for key,v in [('DDR',d),('TADR',t),('L',d-t)]:assert abs(float(r['emergency_'+key])-100*v/g)<1e-9
  if r['seed']=='2001':
   rows=read('trace_'+r['capacity']+'_high_'+r['auth_demand']+'_fifo.csv')
   alarms=[x for x in rows if x['kind']=='emergency']
   assert g==len(alarms) and d==sum(1 for x in alarms if x['rx'] and float(x['rx'])<=float(x['gen'])+.15)
   assert t==sum(1 for x in alarms if x['accepted']=='True' and float(x['decision'])<=float(x['gen'])+.15)
for line in (root/'SHA256SUMS.txt').read_text().splitlines():
 digest,name=line.split('  ')
 assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
print('PASS paired traces, alarm ratios, six seed-2001 event files and SHA256 checks')
