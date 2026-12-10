"""Reproducible descriptive statistics, before UI filters. Standard library only."""
from pathlib import Path
import json,collections
ROOT=Path(__file__).resolve().parents[2];DOC=ROOT/'docs/v3'
d=json.loads((DOC/'analysis.json').read_text(encoding='utf-8'));rs=d['records']
def components(nodes,edges):
 adj={n:set() for n in nodes}
 for a,b in edges:adj[a].add(b);adj[b].add(a)
 unseen=set(nodes);sizes=[]
 while unseen:
  stack=[unseen.pop()];count=0
  while stack:
   n=stack.pop();count+=1
   for nb in adj[n]&unseen:unseen.remove(nb);stack.append(nb)
  sizes.append(count)
 return sorted(sizes,reverse=True)
def graph(mode):
 edges=collections.Counter();labels={};partA=set();partB=set()
 for r in rs:
  if not r['destination_usable'] or not (r['surname_key'] if mode=='surname' else r['origin_usable']):continue
  a='surname:'+r['surname_key'] if mode=='surname' else 'place:'+r['origin_id'];b=('dest:' if mode=='surname' else 'place:')+r['destination_id']
  partA.add(a);partB.add(b);labels[a]=r['surname'] if mode=='surname' else r['origin'];labels[b]=r['destination_label']
  edges[a,b,r['destination_type'],r['corpus']]+=1
 nodes=set(labels);simple={(a,b) for a,b,_,_ in edges if a!=b};comp=components(nodes,simple)
 incoming=collections.Counter();outgoing=collections.Counter()
 for (a,b,kind,source),w in edges.items():incoming[b]+=w;outgoing[a]+=w
 return dict(nodes=len(nodes),edges=len(edges),weight=sum(edges.values()),unique_directed_nonloop_pairs=len(simple),loops=sum(a==b for a,b,_,_ in edges),loop_weight=sum(w for (a,b,_,_),w in edges.items() if a==b),components=len(comp),largest_component=comp[0],component_sizes=comp,density=len(simple)/(len(nodes)*(len(nodes)-1)),partition_sizes=[len(partA),len(partB)],bipartite_density=len(simple)/(len(partA)*len(partB)) if mode=='surname' else None,weight_at_least_2_edges=sum(w>=2 for w in edges.values()),weight_at_least_2_records=sum(w for w in edges.values() if w>=2),top_in_strength=[(labels[k],v) for k,v in incoming.most_common(12)],top_out_strength=[(labels[k],v) for k,v in outgoing.most_common(12)])
summary={'date':'2026-12-10','rows':len(rs),'sources':{}}
for source in ['Pontebba','Moggio','Dogna','Transylvania']:
 rows=[r for r in rs if r['corpus']==source];death=source!='Transylvania'
 country=lambda r:r.get('mapped_country_code') or r['current_country'] or 'Unknown'
 outside=[r for r in rows if country(r).lower() not in ['it','italia','italy','unknown']]
 trans=[r for r in rows if r['region'].lower()=='transilvania']
 summary['sources'][source]=dict(rows=len(rows),mapped_deaths=sum(bool(r['destination_coords']) for r in rows) if death else None,death_origin_lines=sum(bool(r['destination_coords'] and r['origin_coords']) for r in rows) if death else None,geographic_destinations=sum(r['destination_usable'] for r in rows),missing_destination=sum(not r['destination'].strip() for r in rows),outside_current_italy_known=len(outside),transylvania_recorded_region=len(trans),transylvania_among_known_outside=sum(r in outside for r in trans),occupation_groups=dict(collections.Counter(r['occupation_group'] for r in rows)),outside_occupation_groups=dict(collections.Counter(r['occupation_group'] for r in outside)),regions=collections.Counter(r['region'] or 'Unknown' for r in rows).most_common(10),destinations=collections.Counter(r['destination_label'] for r in rows if r['destination_usable']).most_common(10),assumed_origins=sum(r['origin_basis'].startswith('Assumed') for r in rows),child_rows=sum(r['life_stage'].startswith('Child') for r in rows))
summary['graphs']={m:graph(m) for m in ['destination','surname']}
summary['coverage']=dict(death_mapped=sum(a['map_point']=='Included' for a in d['usage_audit']),death_lines=sum(a['map_line']=='Included' for a in d['usage_audit']),context_mapped=sum(a['context_map_point']=='Included' for a in d['usage_audit']))
summary['unmapped_deaths']=[dict(id=r['record_id'],place=r['destination'],reason=r['destination_exclusion_reason'] if not r['destination_usable'] else r.get('mapping_reason','No accepted coordinates')) for r in rs if r['corpus']!='Transylvania' and not r['destination_coords']]
(DOC/'descriptive-statistics.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
