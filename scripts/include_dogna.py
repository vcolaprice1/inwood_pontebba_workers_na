"""Extend the retained release with Dogna without changing other corpora."""
from pathlib import Path
import json,re,csv,unicodedata,collections,copy
ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT if (ROOT/'docs/december-2026').exists() else ROOT/'work/network_dec2026_publish';DEST=REPO/'docs/december-2026'
def norm(v):return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',v).encode('ascii','ignore').decode().lower()).strip()
page=(DEST/'index.html').read_text(encoding='utf-8');data=json.loads(re.search(r'const DATA=(.*?);\s*const MAP_MODE=',page,re.S).group(1))
old_edges=[e for e in data['edges'] if e['source']!='Dogna']
nodes=[]
for n in data['nodes']:
 n=copy.deepcopy(n);n['sources']=[s for s in n['sources'] if s!='Dogna'];n['refs']=[r for r in n['refs'] if not r.startswith('Dogna row ')]
 if n['sources']:nodes.append(n)
archive=json.loads((DEST/'data/full_archive.json').read_text(encoding='utf-8'));dogna=[r for r in archive['records'] if r['corpus']=='Dogna']
nextid=max(int(n['id'][1:]) for n in nodes)+1;review=[];decisions=[];mentions=[];evidence=[]
def place(value,country,row,role,uncertain):
 global nextid
 value=value.strip()
 if not value:return None
 candidates=[n for n in nodes if norm(n['label'])==norm(value) and n['status']!='uncertain' and (not country or norm(n['country'])==norm(country))]
 countries={n['country'] for n in candidates};positions={tuple(n['coords']) for n in candidates if n.get('coords')}
 if not uncertain and candidates and len(countries)==1 and len(positions)<=1:
  n=next((x for x in candidates if x.get('coords')),candidates[0]);decision='Exact locality and compatible country; matched existing repertory'
 else:
  # Reuse an unlocated Dogna node only when its identification is not uncertain.
  n=next((x for x in nodes if not uncertain and x['sources']==['Dogna'] and norm(x['label'])==norm(value) and norm(x['country'])==norm(country) and x['status']!='uncertain'),None)
  if n is None:
   n=dict(id='P'+str(nextid).zfill(4),label=value,country=country,status='uncertain' if uncertain else 'provisional',sources=[],aliases=[],refs=[],coords=None);nextid+=1;nodes.append(n)
  decision='Uncertain identification kept separate' if uncertain else 'New unlocated provisional locality'
 for key,v in [('sources','Dogna'),('aliases',value),('refs','Dogna row '+str(row))]:
  if v not in n[key]:n[key].append(v)
 decisions.append(dict(source='Dogna',row=row,role=role,raw_place=value,country_as_recorded=country,node_id=n['id'],decision=decision))
 mentions.append(dict(node_id=n['id'],source='Dogna',row=row,role=role,raw_place=value,uncertain=uncertain))
 return n['id']
for r in dogna:
 highlights=r['highlighted_cells'].split('; ')
 for cell in highlights:review.append(dict(source='Dogna',row=r['row'],cell=cell,reason='Original highlighted cell; value retained in full archive'))
 birth_unc='Q'+str(r['row']) in highlights
 death_unc=any(col+str(r['row']) in highlights for col in ['S','T','U','V'])
 birth=place(r['birth_place'],'',r['row'],'birth',birth_unc);residence=place(r['residence'],'',r['row'],'residence','R'+str(r['row']) in highlights);death=place(r['death_place'],r['current_country'],r['row'],'death',death_unc)
 for a,b,relation in [(birth,death,'birth_to_death'),(birth,residence,'birth_to_residence'),(residence,death,'residence_to_death')]:
  if a and b:evidence.append(dict(**{'from':a},to=b,relation=relation,source='Dogna',weight=1,refs=['Dogna row '+str(r['row'])],year=r['event_year']))
 if not birth or not death:review.append(dict(source='Dogna',row=r['row'],cell='Q/S',reason='Missing birth or death endpoint: no birthplace inferred from archive municipality'))
index={n['id']:n for n in nodes};agg={}
for e in evidence:
 k=(e['from'],e['to'],e['relation'])
 if k not in agg:agg[k]={k2:copy.deepcopy(v) for k2,v in e.items() if k2!='year'};agg[k]['weight']=0;agg[k]['refs']=[]
 agg[k]['weight']+=1;agg[k]['refs']+=e['refs'];agg[k]['uncertain']=any(index[id]['status']=='uncertain' for id in [e['from'],e['to']])
data['nodes']=nodes;data['edges']=old_edges+list(agg.values())
data['observations']=data.get('observations',[])
payload=json.dumps(data,ensure_ascii=False).replace('</','<\\/')
for name in ['index.html','map.html']:
 p=DEST/name;s=p.read_text(encoding='utf-8');s=re.sub(r'const DATA=.*?;\s*const MAP_MODE=',lambda m:'const DATA='+payload+';\nconst MAP_MODE=',s,flags=re.S)
 if '<option>Dogna</option>' not in s:s=s.replace('<option>Moggio</option>','<option>Moggio</option><option>Dogna</option>')
 s=s.replace('Pontebba · Moggio Udinese · Transylvanian archives','Pontebba · Moggio Udinese · Dogna · Transylvanian archives')
 p.write_text(s,encoding='utf-8')
def write(name,rows,fields):
 with (DEST/'data'/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
write('nodes.csv',[dict(n,sources=';'.join(n['sources']),aliases=';'.join(n['aliases']),refs=';'.join(n['refs']),latitude=n['coords'][0] if n['coords'] else '',longitude=n['coords'][1] if n['coords'] else '') for n in nodes],['id','label','country','status','sources','aliases','refs','latitude','longitude'])
write('edges.csv',[dict(e,refs=';'.join(e['refs'])) for e in data['edges']],['from','to','relation','source','weight','uncertain','refs'])
write('dogna_place_decisions.csv',decisions,['source','row','role','raw_place','country_as_recorded','node_id','decision'])
write('dogna_review.csv',review,['source','row','cell','reason'])
write('dogna_mentions.csv',mentions,['node_id','source','row','role','raw_place','uncertain'])
write('dogna_relations.csv',[dict(e,refs=';'.join(e['refs'])) for e in evidence],['from','to','relation','source','weight','refs','year'])
def metrics(edges):
 es=[e for e in edges if not e.get('uncertain') and e['from']!=e['to'] and e['relation'] in ['birth_to_death','origin_to_workplace_or_residence']]
 ids={e[k] for e in es for k in ['from','to']};pairs={(e['from'],e['to']) for e in es};adj={i:set() for i in ids};strength=collections.Counter()
 for e in es:adj[e['from']].add(e['to']);adj[e['to']].add(e['from']);strength[e['from']]+=e['weight'];strength[e['to']]+=e['weight']
 sizes=[];seen=set()
 for i in ids:
  if i in seen:continue
  todo=[i];seen.add(i);size=0
  while todo:
   u=todo.pop();size+=1
   for v in adj[u]-seen:todo.append(v);seen.add(v)
  sizes.append(size)
 return dict(nodes=len(ids),directed_pairs=len(pairs),typed_links=len(es),weight=sum(e['weight'] for e in es),weak_components=len(sizes),largest_component=max(sizes,default=0),density=len(pairs)/(len(ids)*(len(ids)-1)) if len(ids)>1 else 0,top=[dict(place=index[id]['label'],strength=w) for id,w in strength.most_common(10)])
stats={source:metrics([e for e in data['edges'] if source=='All' or e['source']==source]) for source in ['All','Pontebba','Moggio','Dogna','Transylvania']}
(DEST/'data/metrics.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
(REPO/'inputs/december-2026/integrated_with_dogna.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
summary=dict(dogna_records=len(dogna),total_records=len(archive['records']),relation_observations=dict(collections.Counter(e['relation'] for e in evidence)),mapped_dogna_nodes=sum(n['coords'] is not None and 'Dogna' in n['sources'] for n in nodes),uncertain_dogna_nodes=sum(n['status']=='uncertain' and 'Dogna' in n['sources'] for n in nodes),metrics=stats)
(DEST/'data/dogna_audit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in summary.items() if k!='metrics'},ensure_ascii=False));print('Primary view:',stats['All']);print('Dogna:',stats['Dogna'])
