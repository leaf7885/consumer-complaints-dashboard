"""Fetch complete monthly Washington CFPB complaint partitions. Standard library only."""
import calendar,concurrent.futures,datetime,json,time,urllib.parse,urllib.request,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ENDPOINT='https://www.consumerfinance.gov/data-research/consumer-complaints/search/api/v1/'
YEAR=2025

def fetch_month(month):
 start=f'{YEAR}-{month:02d}-01';end=f'{YEAR}-{month:02d}-{calendar.monthrange(YEAR,month)[1]}'
 params={'size':10000,'state':'WA','date_received_min':start,'date_received_max':end,'no_aggs':'true'}
 url=ENDPOINT+'?'+urllib.parse.urlencode(params)
 for attempt in range(3):
  try:
   with urllib.request.urlopen(url,timeout=100) as res:raw=json.load(res)
   assert not raw.get('timed_out'), 'API timed out'
   hits=raw['hits'];total=hits['total'];total=total['value'] if isinstance(total,dict) else total
   rows=[x['_source'] for x in hits['hits']]
   assert len(rows)==total, f'Partition truncated: {len(rows)} of {total}; split into smaller date windows'
   assert all(r.get('state')=='WA' and start<=r['date_received'][:10]<=end for r in rows)
   print(start,total,flush=True)
   return rows,{'start':start,'end':end,'count':total,'url':url}
  except Exception:
   if attempt==2:raise
   time.sleep(2)

def main():
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:parts=list(pool.map(fetch_month,range(1,13)))
 rows=[r for rs,_ in parts for r in rs];ids=[str(r['complaint_id']) for r in rows];assert len(ids)==len(set(ids)),'Duplicate complaint IDs'
 out=[]
 for r in rows:
  # No ZIP codes or full narratives are redistributed in this portfolio snapshot.
  out.append({k:r.get(k) or '' for k in ['complaint_id','date_received','date_sent_to_company','product','sub_product','issue','sub_issue','company','state','timely','company_response','submitted_via']})
 out.sort(key=lambda r:(r['date_received'],str(r['complaint_id'])))
 payload={'meta':{'source':'CFPB Consumer Complaint Database','source_url':'https://www.consumerfinance.gov/data-research/consumer-complaints/','retrieved_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'All API-published Washington State complaints received in calendar year 2025','state':'WA','year':YEAR,'record_count':len(out),'complete_partitions':True,'partitions':[m for _,m in parts],'excluded_fields':['ZIP code','consumer narrative'],'limitations':['Complaints are allegations, not verified fraud.','Not a representative sample; counts lack exposure denominators.','Product and issue taxonomy changes affect comparisons.','Historical records can change after publication.']},'records':out}
 path=ROOT/'data/complaints.json';path.parent.mkdir(exist_ok=True);temp=path.with_suffix('.tmp');temp.write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':')));temp.replace(path)
 (ROOT/'data/complaints.js').write_text('window.COMPLAINT_DATA='+json.dumps(payload,ensure_ascii=False,separators=(',',':'))+';')
 (ROOT/'data/provenance.json').write_text(json.dumps(payload['meta'],indent=2))
 print('SAVED',len(out),'records',path.stat().st_size,'bytes',flush=True)
if __name__=='__main__':main()
