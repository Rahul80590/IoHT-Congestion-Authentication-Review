import csv,json
from pathlib import Path
v=Path(__file__).parent/'review'
def load(name):
 with (v/name).open(newline='') as f:return list(csv.DictReader(f))
ids=load('candidate_linkage.csv')
r=load('register_identifiers.csv')
assert len(r)==3933
pairs={(x['record_id'],x['doi']) for x in r}
assert len(ids)==len({x['doi'] for x in ids})==len({x['id'] for x in ids})==89
assert all((x['register_id'],x['doi']) in pairs and x['author_decision']=='Pending' for x in ids)
assert sum(x['proposed_use']=='Selected claim' for x in ids)==41
assert sum(bool(x['review5_ref']) for x in ids)==36
p=load('pubmed_stream_pmids.csv')
assert len(p)==243 and len(set(x['pmid'] for x in p))==229
for i in range(1,5):
 s='S'+str(i)
 assert sorted(x['pmid'] for x in p if x['stream']==s)==sorted(json.loads((v/(s+'_esearch.json')).read_text())['esearchresult']['idlist'])
for x in load('provisional_QA.csv'):
 assert sum(int(x[k]) for k in ['Y','P','N','NA','U'])==int(x['total'])
print('PASS review counts, candidate DOI linkage, archived PubMed IDs and QA row totals')

warnings=load('pubmed_phrase_warnings.csv')
assert len(warnings)==11
for s in ('S1','S2','S3','S4'):
 recorded=json.loads((v/(s+'_esearch.json')).read_text())['esearchresult']['warninglist']['quotedphrasesnotfound']
 assert [a['quoted_phrase_not_found'] for a in warnings if a['stream']==s]==recorded
assert sum(bool(x['review5_ref']) and x['proposed_use']=='Selected claim' for x in ids)==22
print('PASS original warning records and proposal counts')
