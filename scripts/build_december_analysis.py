from pathlib import Path
import csv,json,re,unicodedata,collections,shutil,urllib.request,html
ROOT=Path(__file__).resolve().parents[1]
IN_REPO=(ROOT/'docs/december-2026').exists() and (ROOT/'scripts/december_explorer.html').exists()
SRC=ROOT/'inputs/december-2026' if IN_REPO else ROOT/'outputs/network_december_2026'
REPO=ROOT if IN_REPO else ROOT/'work/network_dec2026_publish'
MAP=None if IN_REPO else ROOT/'work/map_dec2026_publish'
OLD=ROOT/'inputs/pontebba-july-2026' if IN_REPO else Path(r'D:\Doc\Università\UNITO\INWOOD\GIS\Network Analysis\Gephi_150726')
DEST=REPO/'docs/december-2026'; DEST.mkdir(exist_ok=True)
def read(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def norm(s):return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip()
oldnodes=read(OLD/'nodes_gephi.csv'); newnodes=read(SRC/'nodes_provisional.csv'); mentions=read(SRC/'place_mentions.csv')
nodes={};lookup={};newmap={};oldmap={};decisions=[]
# Only exact normalised locality names compatible with the supplied country are merged.
def add(label,country,status,source,alias,ref,coords=None,unique=''):
 key=(norm(label),norm(country),unique)
 if key not in lookup:
  id='P'+str(len(nodes)+1).zfill(4);lookup[key]=id;nodes[id]=dict(id=id,label=label,country=country,status=status,sources=set(),aliases=set(),refs=set(),coords=coords)
 id=lookup[key];n=nodes[id];n['sources'].add(source);n['aliases'].add(alias);n['refs'].add(ref)
 if coords and not n['coords']:n['coords']=coords
 return id
for n in oldnodes:
 coords=None
 try:
  lat,lon=float(n['latitude']),float(n['longitude'])
  if -90<=lat<=90 and -180<=lon<=180:coords=[lat,lon]
 except (ValueError,TypeError):pass
 oldmap[n['Id']]=add(n['Label'],n['state_current'],'legacy_georeferenced','Pontebba',n['georef_full'],n['Id'],coords,unique=n['Id'])
byname=collections.defaultdict(list)
for n in oldnodes:byname[norm(n['Label'])].append(n)
for n in newnodes:
 related=[m for m in mentions if m['node_id']==n['id']];unc=n['status']=='uncertain'
 label=n['label'];country=n['country_current'];candidates=byname[norm(label)]
 candidates=[p for p in candidates if not country or norm(p['state_current'])==norm(country)]
 # An exact name alone cannot resolve multiple countries or coordinate conflicts.
 countries={p['state_current'] for p in candidates};positions={(p['latitude'],p['longitude']) for p in candidates}
 if not unc and candidates and len(countries)==1 and len(positions)==1:
  country=candidates[0]['state_current'];target=oldmap[candidates[0]['Id']]
  for m in related:
   nodes[target]['sources'].add(m['source']);nodes[target]['aliases'].add(m['raw_place']);nodes[target]['refs'].add(m['source']+' row '+m['row'])
  newmap[n['id']]=target;decisions.append(dict(new_id=n['id'],place=label,decision='Exact locality with unique legacy country/coordinates',target=target))
 else:
  for m in related:
   target=add(label,country,'uncertain' if unc else 'provisional',m['source'],m['raw_place'],m['source']+' row '+m['row'],unique=n['id'] if unc else '')
  newmap[n['id']]=target
  decisions.append(dict(new_id=n['id'],place=label,decision='Unresolved: preserved as separate provisional node',target=target))
edges=[]
for e in read(OLD/'edges_birth_death_gephi.csv'):
 if e['Source'] in oldmap and e['Target'] in oldmap:edges.append(dict(from_=oldmap[e['Source']],to=oldmap[e['Target']],relation='birth_to_death',source='Pontebba',weight=int(float(e['Weight'])),refs=e['Id']))
for e in read(SRC/'relations_evidence.csv'):
 edges.append(dict(from_=newmap[e['source_node']],to=newmap[e['target_node']],relation=e['relation'],source=e['source'],weight=1,refs=e['source']+' row '+e['row']))
agg={}
for e in edges:
 k=(e['from_'],e['to'],e['relation'],e['source'])
 if k not in agg:agg[k]=dict(**{'from':e['from_']},to=e['to'],relation=e['relation'],source=e['source'],weight=0,refs=[],uncertain=nodes[e['from_']]['status']=='uncertain' or nodes[e['to']]['status']=='uncertain')
 agg[k]['weight']+=e['weight'];agg[k]['refs'].append(e['refs'])
edges=list(agg.values())
for n in nodes.values():
 for k in ['sources','aliases','refs']:n[k]=sorted(n[k])
def write(p,rows,fields):
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
(DEST/'data').mkdir(exist_ok=True);(DEST/'assets').mkdir(exist_ok=True)
for p in SRC.glob('*.csv'):shutil.copy2(p,DEST/'data'/p.name)
write(DEST/'data/nodes.csv',[dict(n,sources=';'.join(n['sources']),aliases=';'.join(n['aliases']),refs=';'.join(n['refs']),latitude=n['coords'][0] if n['coords'] else '',longitude=n['coords'][1] if n['coords'] else '') for n in nodes.values()],['id','label','country','status','sources','aliases','refs','latitude','longitude'])
write(DEST/'data/edges.csv',[dict(e,refs=';'.join(e['refs'])) for e in edges],['from','to','relation','source','weight','uncertain','refs'])
write(DEST/'data/reconciliation.csv',decisions,['new_id','place','decision','target'])
def metrics(es):
 ids={e[k] for e in es for k in ['from','to']};adj={i:set() for i in ids};st=collections.Counter();pairs=set()
 for e in es:
  adj[e['from']].add(e['to']);adj[e['to']].add(e['from']);st[e['from']]+=e['weight'];st[e['to']]+=e['weight'];pairs.add((e['from'],e['to']))
 seen=set();sizes=[]
 for i in ids:
  if i in seen:continue
  todo=[i];size=0;seen.add(i)
  while todo:
   u=todo.pop();size+=1
   for v in adj[u]-seen:seen.add(v);todo.append(v)
  sizes.append(size)
 return dict(nodes=len(ids),directed_pairs=len(pairs),typed_links=len(es),weight=sum(e['weight'] for e in es),weak_components=len(sizes),largest_component=max(sizes,default=0),density=len(pairs)/(len(ids)*(len(ids)-1)) if len(ids)>1 else 0,top=[dict(place=nodes[i]['label'],strength=w) for i,w in st.most_common(10)])
stats={}
for source in ['All','Pontebba','Moggio','Transylvania']:
 # Main comparison uses one relation per corpus to avoid counting the same record as several migrations.
 es=[e for e in edges if not e['uncertain'] and e['from']!=e['to'] and (source=='All' or e['source']==source) and e['relation'] in ['birth_to_death','origin_to_workplace_or_residence']]
 stats[source]=metrics(es)
(DEST/'data/metrics.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
template=(ROOT/('scripts' if IN_REPO else 'work')/'december_explorer.html').read_text(encoding='utf-8');payload=json.dumps(dict(nodes=list(nodes.values()),edges=edges),ensure_ascii=False).replace('</','<\\/')
js=urllib.request.urlopen('https://unpkg.com/vis-network@9.1.9/dist/vis-network.min.js').read();(DEST/'assets/vis-network.min.js').write_bytes(js)
for mode,name in [(False,'index.html'),(True,'map.html')]:
 s=template.replace('__DATA__',payload).replace('__MAP_MODE__',str(mode).lower()).replace('INDEX_URL','../index.html').replace('OTHER_URL','index.html' if mode else 'map.html').replace('OTHER_LABEL','Open network graph' if mode else 'Open geographic view').replace('ASSET_JS','https://unpkg.com/leaflet@1.9.4/dist/leaflet.js' if mode else 'assets/vis-network.min.js')
 (DEST/name).write_text(s,encoding='utf-8')
report='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>INWOOD December 2026: methods and results</title><style>body{max-width:980px;margin:40px auto;padding:0 20px;font:17px/1.6 Arial;color:#363836}a{color:#40503d}table{border-collapse:collapse;width:100%}td,th{padding:9px;border-bottom:1px solid #ccc;text-align:left}h1,h2{color:#40503d}</style><a href="index.html">Open interactive network</a><h1>Integrated place network — December 2026</h1><p>The update combines the previous Pontebba corpus with 223 completed Moggio records and 89 Transylvanian archival observations. Original workbooks remain unchanged. The network distinguishes birth–death, birth–residence, residence–death and origin–workplace/residence relations.</p><h2>Interpretation and uncertainty</h2><p>Weights represent documentary attestations. They do not measure unique people or independently observed journeys. Multiple relations and repeated family mentions must not be added as independent migrants. Shared place nodes indicate convergence between corpora, not identification of the same person.</p><p>Highlighted geographical cells and explicit textual doubts remain uncertain, separately identified, and excluded by default. Unmarked places remain provisional unless linked to the previous georeferenced repertory. Only exact locality names with compatible country and a unique legacy coordinate pair are reconciled automatically. The reconciliation table records every decision. The map shows only inherited coordinates; absence from the map does not mean absence from the graph.</p><p>Industrial colonies are kept separate from their municipalities. Newborn and infant descriptions are not geographical nodes. Multiple dated destinations require event-level transcription. Birth/death dates entered in arrival/departure fields are not treated as migration dates. The timeline of the legacy map therefore remains specific to its original corpus.</p><h2>Network measures</h2><p>The following comparison excludes explicit uncertainty and same-place relations. It uses birth–death for the Italian corpora and origin–workplace/residence for Transylvania. The combined view is a heterogeneous evidence network: cross-corpus weights should be interpreted with the different source structures in mind. Density uses unique directed place pairs; parallel source/type links are collapsed for this measure.</p>'''
report+='<table><tr><th>Corpus</th><th>Nodes</th><th>Directed pairs</th><th>Attestations</th><th>Weak components</th><th>Density</th></tr>'
for s,m in stats.items():report+=f"<tr><td>{s}</td><td>{m['nodes']}</td><td>{m['directed_pairs']}</td><td>{m['weight']}</td><td>{m['weak_components']}</td><td>{m['density']:.6f}</td></tr>"
report+='</table><h2>Prominent nodes in the selected evidence model</h2>'
for s,m in stats.items():report+='<h3>'+s+'</h3><p>'+', '.join(html.escape(n['place'])+' ('+str(n['strength'])+')' for n in m['top'])+'</p>'
shared=[n for n in nodes.values() if len(n['sources'])>1 and n['status']!='uncertain'];report+='<h2>Cross-corpus places</h2><p>'+', '.join(html.escape(n['label'])+' ['+', '.join(n['sources'])+']' for n in shared)+'</p>'
report+='''<h2>Limits and further review</h2><p>Local archive selection shapes the prominence of Pontebba and Moggio. Hospital destinations such as Udine reflect medical care as well as mobility. Missing coordinates and variant historical names limit spatial comparisons. No uncertain country is silently corrected and no person-level linkage is claimed. Modern state boundaries are analytical labels rather than historical jurisdictions.</p><p>Legacy Pontebba node identifiers are retained separately, including repeated labels. Matching new evidence to a legacy locality requires a compatible country and one unique coordinate pair. Unlocated or ambiguous places remain visible in the graph and review queue. Coordinates of industrial colonies are not replaced with the centre of their municipality.</p><p>The Moggio workbook’s Conti sheet retains a PONTEBBA heading and inherited summaries; counts here are calculated from completed Data Entry records. Blank numbered rows are excluded. The Transylvania All data sheet contains 89 populated rows despite a formatted range of 1001 rows; the Origin and Destination helper sheets are not matched by row to All data.</p><h2>Downloads and provenance</h2><p><a href="data/nodes.csv">Integrated nodes</a> · <a href="data/edges.csv">Typed weighted relations</a> · <a href="data/reconciliation.csv">Reconciliation decisions</a> · <a href="data/place_mentions.csv">Original place mentions</a> · <a href="data/review_queue.csv">Review queue</a> · <a href="data/metrics.json">Metrics</a></p><p>Sources: Moggio Udinese Stato civile Morti.xlsx, Data Entry; Wood Workers in Transylvania_03.12.2026.xlsx, All data; previous Pontebba nodes and birth–death edges (July 2026). Local source workbooks have not been uploaded. Public data retain geographical evidence references and omit personal-name columns from the integrated node and edge tables.</p></html>'''
(DEST/'report.html').write_text(report,encoding='utf-8')
# Public download excludes records.csv because names are unnecessary for place-network inspection.
if (DEST/'data/records.csv').exists():(DEST/'data/records.csv').unlink()
# Retain existing entry pages, add a prominent current-release link.
entrypoints=[(REPO/'docs/index.html','december-2026/index.html')]
if MAP: entrypoints.append((MAP/'index.html','december-2026/map.html'))
for p,link in entrypoints:
 s=p.read_text(encoding='utf-8');banner='<div style="position:relative;z-index:2000;padding:12px 20px;background:#40503d;color:white;font:16px Arial"><a style="color:white" href="'+link+'">December 2026 update: Pontebba, Moggio Udinese and Transylvanian archives — open integrated analysis</a></div>'
 s=re.sub(r'<div style="position:relative;z-index:2000;[^>]*><a[^>]*>December 2026 update:.*?</a></div>','',s)
 s=re.sub(r'(<body[^>]*>)',lambda m:m.group(0)+banner,s,count=1);p.write_text(s,encoding='utf-8')
if MAP:
 mapdest=MAP/'december-2026';shutil.copytree(DEST,mapdest,dirs_exist_ok=True)
(REPO/'scripts').mkdir(exist_ok=True)
if not IN_REPO:
 shutil.copy2(ROOT/'work/publish_december_analysis.py',REPO/'scripts/build_december_analysis.py')
 shutil.copy2(ROOT/'work/december_explorer.html',REPO/'scripts/december_explorer.html')
 for folder,files in [('december-2026',['nodes_provisional.csv','place_mentions.csv','relations_evidence.csv','review_queue.csv']),('pontebba-july-2026',['nodes_gephi.csv','edges_birth_death_gephi.csv'])]:
  dest=REPO/'inputs'/folder;dest.mkdir(parents=True,exist_ok=True)
  for name in files:shutil.copy2((SRC if folder=='december-2026' else OLD)/name,dest/name)
print(json.dumps(stats,ensure_ascii=False,indent=2));print('shared nodes',len(shared),'mapped',sum(bool(n['coords']) for n in nodes.values()))
