"""Run from any working directory. Uses only the Python standard library."""
from pathlib import Path
import sys, subprocess, tempfile, hashlib, shutil, csv, statistics, random, itertools
base=Path(__file__).resolve().parent
def check(test,msg):
    if not test: raise SystemExit('FAIL '+msg)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
if __debug__ is False: raise SystemExit('Use Python without -O')
manifest=base/'SHA256SUMS.txt'
if manifest.exists():
    for line in manifest.read_text().splitlines():
        h,f=line.split('  ',1)
        check(digest(base/f)==h,f)
    print('PASS package checksums',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    script=shutil.copy(base/'code/run_pilot.py',root)
    subprocess.run([sys.executable,'-I',script],check=True,cwd=root)
    def load(file):
        with file.open(newline='') as f: return list(csv.DictReader(f))
    data=load(root/'run_metrics.csv')
    grid={(int(x['seed']),x['load'],x['auth_demand'],x['policy']):x for x in data}
    seeds=range(1001,1031)
    check(len(data)==240 and set(grid)==set(itertools.product(seeds,['low','high'],['low','high'],['fifo','priority'])),'matched design')
    delta=[float(grid[s,'high','high','fifo']['emergency_TADR'])-float(grid[s,'high','low','fifo']['emergency_TADR']) for s in seeds]
    rng=random.Random(812)
    b=sorted(statistics.mean(rng.choices(delta,k=30)) for _ in range(5000))
    contrast=[round(v,2) for v in (statistics.mean(delta),b[124],b[4874])]
    check(contrast==[-78.77,-79.58,-77.87],'session demand contrast')
    print('PASS high-load FIFO alarm TADR, 48 minus 8 jobs/s (pp), mean and 95% interval',contrast)
    refs=list((base/'results').glob('*.csv'))
    check(len(refs)==11,'expected 11 archived CSVs')
    for f in refs: check(digest(root/f.name)==digest(f),'byte comparison '+f.name)
    print('PASS all 11 regenerated CSVs match archived bytes')
    for row in load(base/'review/pilot_table.csv'):
        match=[x for x in load(root/'summary.csv') if x['load']==row['load'] and x['auth_demand']==row['auth_demand'] and x['policy']==row['policy']]
        check(len(match)==1,'table keys')
        for k in list(row)[3:]: check(format(float(match[0][k]),'.2f')==row[k],k)
    print('PASS reported pilot table, 8 settings and 56 percentages')
