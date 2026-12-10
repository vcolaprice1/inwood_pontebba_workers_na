"""Build a separate interpretative release; never change source workbooks or v2."""
from pathlib import Path
import json,re,shutil,collections,unicodedata,hashlib,csv
import openpyxl
ROOT=Path(__file__).resolve().parent
DOC=ROOT.parents[1]/'docs' if (ROOT.parents[1]/'docs').exists() else ROOT/'network_dec2026_publish/docs'
OLD=DOC/'december-2026'
V2=DOC/'version-2'
if not V2.exists():
 V2.mkdir()
 for p in list(DOC.iterdir()):
  if p.name in ['version-2','v3']:continue
  if p.is_dir():shutil.copytree(p,V2/p.name)
  else:shutil.copy2(p,V2/p.name)
 p=V2/'index.html';s=p.read_text(encoding='utf-8').replace('https://vcolaprice1.github.io/inwood_workers/','december-2026/map.html');p.write_text(s,encoding='utf-8')
OUT=DOC/'v3';OUT.mkdir(exist_ok=True)
archive=json.loads((OLD/'data/full_archive.json').read_text(encoding='utf-8'))
base=Path(r'D:\Doc\Università\UNITO\INWOOD\GIS\Network Analysis')
(OUT/'originals').mkdir(exist_ok=True)
for m in archive['manifest']:
 src=base/('020726' if m['corpus']=='Pontebba' else '122026')/m['file']
 assert hashlib.sha256(src.read_bytes()).hexdigest()==m['sha256'], 'Source changed: rebuild archive before proceeding'
 shutil.copy2(src,OUT/'originals'/m['file'])

# Revised workbook inserts a sparse simplification column D; all existing fields
# must still match row-for-row before applying the user's origin substitutions.
revision=base/'122026/Wood Workers in Transylvania_03.12.2026 con semplificazione origine.xlsx'
wb=openpyxl.load_workbook(revision,data_only=False);ws=wb['All data']
oldfile=next(m['file'] for m in archive['manifest'] if m['corpus']=='Transylvania')
oldws=openpyxl.load_workbook(base/'122026'/oldfile,data_only=False)['All data']
trans=[r for r in archive['records'] if r['corpus']=='Transylvania']
assert len(trans)==sum(any(ws.cell(i,j).value is not None for j in [1,2,3]) for i in range(2,ws.max_row+1))
changes=[]
for r in trans:
 row=r['row']
 for j in range(1,15):
  assert oldws.cell(row,j).value==ws.cell(row,j if j<4 else j+1).value, f'Revision row mismatch: {row}, column {j}'
 original=r['origin_place'];simplified=ws.cell(row,4).value
 r['origin_original']=original
 if simplified is not None and str(simplified).strip():
  r['origin_place']=str(simplified).strip()
  r['origin_correction_source']=f'{revision.name}, All data!D{row}'
  changes.append(dict(record=r['record_id'],original=original,origin=r['origin_place'],cell=f'D{row}'))
 r['source_file']=revision.name
 r['raw']={'Transylvania | '+c.column_letter+' | '+str(ws.cell(1,c.column).value):c.value for c in ws[row]}
 r['highlighted_cells']='; '.join(c.coordinate for c in ws[row] if c.fill.patternType and c.value is not None)
 r['cell_comments']={c.coordinate:c.comment.text for c in ws[row] if c.comment}
for m in archive['manifest']:
 if m['corpus']=='Transylvania':m.update(file=revision.name,columns=15,sha256=hashlib.sha256(revision.read_bytes()).hexdigest())
shutil.copy2(revision,OUT/'originals'/revision.name)
(OUT/'origin-corrections.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),encoding='utf-8')
data=json.loads(re.search(r'const DATA=(.*?);\s*const MAP_MODE=',(OLD/'index.html').read_text(encoding='utf-8'),re.S).group(1))
def norm(s):return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower()).strip()
index=collections.defaultdict(list)
for n in data['nodes']:
 for alias in set([n['label']]+n['aliases']):index[norm(alias)].append(n)
def match(s,country=''):
 if norm(s) in ['moggio','moggio udinese'] and (not country or norm(country) in ['italia','italy']):
  return next(n for n in data['nodes'] if n['label']=='Moggio Udinese' and n.get('coords'))
 candidates=[n for n in index[norm(s)] if n['status']!='uncertain' and (not country or not n['country'] or norm(n['country'])==norm(country))]
 positions={tuple(n['coords']) for n in candidates if n.get('coords')}
 if len(positions)>1:return None
 return next((n for n in candidates if n.get('coords')),candidates[0] if candidates else None)

def rawcell(r,col):
 return next((v for k,v in r['raw'].items() if k.split(' | ')[1]==col),None)
def parse_coords(value):
 if not isinstance(value,str):return None
 try:
  parts=[float(x.strip()) for x in value.split(',')]
  if len(parts)==2 and -90<=parts[0]<=90 and -180<=parts[1]<=180:return parts
 except ValueError:pass
 return None
def death_flag(r):
 cols=['Z','AA','AB','AC','AD','AG'] if r['corpus']=='Pontebba' else ['S','T','U','V']
 return any(col+str(r['row']) in r['highlighted_cells'].split('; ') for col in cols)

# Use existing source coordinates, not newly inferred geocodes. Share a coordinate
# only for an exact locality/country pair with a single unflagged coordinate.
source_locations=collections.defaultdict(dict)
for source_record in archive['records']:
 if source_record['corpus']!='Pontebba':continue
 coords=parse_coords(rawcell(source_record,'AD'))
 if coords and not death_flag(source_record):
  key=(norm(source_record['death_place']),norm(source_record['current_country']))
  source_locations[key][tuple(coords)]=rawcell(source_record,'AG') or source_record['death_place']
records=[]
for r in archive['records']:
 r=dict(r);italian=r['corpus']!='Transylvania';raworigin=r['birth_place'] if italian else r['origin_place']
 origin=raworigin or ({'Moggio':'Moggio Udinese'}.get(r['corpus'],r['corpus']) if italian else '')
 destination=r['death_place'] if italian else r['workplace_or_residence']
 child_locality=False
 if not italian and re.match(r'^.*?(?:newborn|infant)\s+-\s+\S',destination,re.I):
  r['destination_original']=destination
  destination=re.split(r'\s+-\s+',destination,maxsplit=1)[1].strip();child_locality=True
 a=match(origin);b=match(destination,r['current_country'] if italian else '')
 r.update(origin=origin,origin_basis='Explicit source field' if raworigin else 'Assumed from register municipality' if italian else 'Unknown',destination=destination,destination_type='Death place (plausible destination)' if italian else 'Recorded workplace/residence',origin_id=a['id'] if a else 'origin:'+norm(origin),destination_id=b['id'] if b else 'destination:'+norm(destination),origin_coords=a.get('coords') if a else None,destination_coords=b.get('coords') if b and not r['uncertain'] else None,destination_label=b['label'] if b else destination)
 if child_locality:r['destination_type']='Child locality: family-origin association, not individual migration'
 if r['corpus']=='Pontebba':
  supplied_origin=parse_coords(rawcell(r,'Q'))
  origin_flag=any(c+str(r['row']) in r['highlighted_cells'].split('; ') for c in ['Q','T'])
  if supplied_origin and not origin_flag and not r['origin_coords']:
   r['origin_coords']=supplied_origin;r['origin_mapping_reason']='Coordinates supplied in original birth/origin record (Q)'
   if not a:
    exact_origin=match(str(rawcell(r,'T') or origin))
    if exact_origin and exact_origin.get('coords')==supplied_origin:r['origin_id']=exact_origin['id']
 if italian:
  r['death_place_uncertain']=death_flag(r)
  r['destination_coords']=b.get('coords') if b and not r['death_place_uncertain'] else None
  r['mapping_reason']='Matched existing place repertory' if r['destination_coords'] else 'No unambiguous coordinate match in the existing repertory'
  supplied=parse_coords(rawcell(r,'AD')) if r['corpus']=='Pontebba' else None
  coordinate_flag=any(c+str(r['row']) in r['highlighted_cells'].split('; ') for c in ['AD','AG'])
  geocoded_name=rawcell(r,'AG') if supplied else None
  if supplied and not coordinate_flag:
   r['destination_coords']=supplied;r['mapping_reason']='Coordinates supplied in original death record (AD)'
   if r['death_place_uncertain']:r['mapping_reason']+='; place name/region flagged in source'
  elif not r['destination_coords'] and not r['death_place_uncertain']:
   candidates=source_locations.get((norm(destination),norm(r['current_country'])),{})
   if len(candidates)==1:
    coords,geocoded_name=next(iter(candidates.items()));r['destination_coords']=list(coords);r['mapping_reason']='Exact locality and country matched to unique existing source coordinates'
   elif len(candidates)>1:r['mapping_reason']='Several source coordinates for this locality; identification requires review'
  if not r['destination_coords'] and r['death_place_uncertain']:r['mapping_reason']='Death locality or its coordinates flagged for review in the source'
  if r['destination_coords']:
   # Prefer the source's geocoded locality when the broad historical name is ambiguous.
   exact=match(str(geocoded_name),r['current_country']) if geocoded_name else None
   if exact and exact.get('coords')==r['destination_coords']:
    r['destination_id']=exact['id'];r['destination_label']=exact['label']
   elif not b or b.get('coords')!=r['destination_coords']:
    r['destination_id']='geocoded:'+','.join(str(v) for v in r['destination_coords']);r['destination_label']=destination
 if r.get('origin_correction_source'):r['origin_basis']='User-supplied simplified origin (column D); not necessarily birthplace'
 age=None
 try:age=float(r['age_years'])
 except (ValueError,TypeError):pass
 if age is None and (r['age_months'] or r['age_days']):age=0
 baby=child_locality or bool(re.search(r'newborn|infant|neonat|stillborn|young child', ' '.join([destination,r['occupation'],r['notes']]),re.I))
 child=baby or (age is not None and age<18)
 same=a and b and a['id']==b['id']
 locally_born=child and (same or (not italian and baby and bool(re.search(r'date of birth',r['notes'],re.I))))
 r['life_stage']='Child born at recorded destination' if locally_born else 'Child / infant (under 18)' if child else 'Adult (18+)' if age is not None and age>=18 else 'Age unknown'
 if r.get('death_place_uncertain',r['uncertain']):r['destination_id']='uncertain:'+r['record_id']
 r['destination_usable']=bool(destination) and not bool(re.search(r'newborn|infant|young child|not applicable|not recorded|\(1912\);',destination,re.I))
 r['destination_exclusion_reason']='' if r['destination_usable'] else 'Missing destination field' if not destination else 'Several dated localities in one field: requires event-by-event transcription' if '(1912);' in destination else 'Field describes age/status, not a destination locality'
 r['origin_usable']=bool(origin.strip()) and not bool(re.fullmatch(r'not recorded|unknown|not applicable|\?',origin.strip(),re.I))
 r['surname_key']=norm(r['surname'])
 occ=norm(r['occupation'])
 r['occupation_group']='Forestry / timber' if re.search(r'bosc|forest|woodcutt|sawmill|legnai|carbona|lumber',occ) else 'Construction / stonework' if re.search(r'murator|mason|costruz|construct|tagliapiet|scalpell|stone|edil',occ) else 'Unknown / not applicable' if occ in ['', 'not applicable','not recorded'] else 'Other recorded occupation'
 r['region_group']=r['region'] or ('Not specified (Transylvanian archive)' if not italian else 'Not specified')
 records.append(r)
# A reviewed gazetteer adds coordinates without changing original workbook fields.
review_path=ROOT/'geocoding-review.json'
geocoding_review=json.loads(review_path.read_text(encoding='utf-8')) if review_path.exists() else []
record_by_id={r['record_id']:r for r in records}
for entry in geocoding_review:
 for rid in entry['record_ids']:
  assert rid in record_by_id, 'Unknown gazetteer record: '+rid
  r=record_by_id[rid];field=entry['field']
  r[field+'_geocoding']=entry
  if entry['coordinates']:
   lat,lon=entry['coordinates'];assert -90<=lat<=90 and -180<=lon<=180
   r[field+'_coords']=[lat,lon]
   # Retain shared place identifiers where already established. Otherwise use
   # the reviewed locality, not the original misspelling, as the network key.
   if not entry.get('preserve_place_id') and r[field+'_id'].startswith(('uncertain:','origin:','destination:')):
    r[field+'_id']='reviewed:'+norm(entry['identified_name'])+':'+entry['country_code']
   if field=='destination':
    if not entry.get('preserve_label'):r['destination_label']=entry['identified_name']
    r['mapped_country_code']=entry['country_code']
    if entry.get('map_label'):r['map_label']=entry['map_label']
    r['mapping_reason']=entry['reason']
   else:r['origin_mapping_reason']=entry['reason']
  elif field=='destination' and not r['destination_coords']:r['mapping_reason']=entry['reason']
  elif field=='origin' and not r['origin_coords']:r['origin_mapping_reason']=entry['reason']
(OUT/'geocoding-review.json').write_text(json.dumps(geocoding_review,ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'geocoding-review.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=['record_id','field','original_place','identified_name','status','latitude','longitude','country_code','precision','reason','sources']);writer.writeheader()
 for entry in geocoding_review:
  for rid in entry['record_ids']:
   coords=entry['coordinates'] or ['', '']
   writer.writerow(dict(record_id=rid,field=entry['field'],original_place=record_by_id[rid][entry['field']],identified_name=entry['identified_name'],status=entry['status'],latitude=coords[0],longitude=coords[1],country_code=entry['country_code'],precision=entry['precision'],reason=entry['reason'],sources=' | '.join(entry['sources'])))
events_path=ROOT/'map-context-events.json'
if events_path.exists():
 for rid,events in json.loads(events_path.read_text(encoding='utf-8')).items():record_by_id[rid]['map_events']=events
people=collections.defaultdict(list)
for r in records:
 if r['surname'] and r['name']:people[norm(r['surname']+' '+r['name'])].append(r)
family_candidates=[]
for r in records:
 for role,full in [('mother',' '.join([r['mother_surname'],r['mother_name']])),('spouse',' '.join([r['spouse_surname'],r['spouse_name']]))]:
  if not (r[role+'_surname'] and r[role+'_name']):continue
  for other in people[norm(full)]:
   if other['corpus']!=r['corpus']:family_candidates.append(dict(record=r['record_id'],candidate=other['record_id'],role=role,name=full,status='Exact-name candidate only; identity and chronology require review'))
audit=[]
for r in records:
 death=r['corpus']!='Transylvania'
 map_reason='Not a death-place source: workplace/residence or child-locality evidence' if not death else r['destination_exclusion_reason'] if not r['destination_usable'] else r.get('mapping_reason','No destination coordinates') if not r['destination_coords'] else ''
 graph_reason=r['destination_exclusion_reason'] if not r['destination_usable'] else 'Origin missing or not recorded' if not r['origin_usable'] else ''
 surname_reason=r['destination_exclusion_reason'] if not r['destination_usable'] else 'Surname missing' if not r['surname_key'] else ''
 row=dict(record_id=r['record_id'],source=r['corpus'],archive='Included',map_point='Included' if not map_reason else 'Not included',map_point_reason=map_reason,map_line='Included' if not map_reason and r['origin_coords'] else 'Not included',map_line_reason=map_reason or ('Origin has no accepted coordinates; destination point remains visible' if not r['origin_coords'] else ''),place_network='Included' if not graph_reason else 'Not included',place_network_reason=graph_reason,surname_network='Included' if not surname_reason else 'Not included',surname_network_reason=surname_reason)
 if not map_reason and not r['origin_coords'] and r.get('origin_mapping_reason'):row['map_line_reason']=r['origin_mapping_reason']+' Destination point remains visible.'
 context_ok=not death and (bool(r.get('map_events')) or (r['destination_usable'] and bool(r['destination_coords'])))
 row['context_map_point']='Included' if context_ok else 'Not included'
 row['context_map_reason']='Optional non-death layer: workplace/residence or child-locality association; not a death destination' if context_ok else 'Death evidence belongs to the death layer' if death else r['destination_exclusion_reason'] or r.get('mapping_reason','No accepted coordinates')
 audit.append(row)
(OUT/'data-usage-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'data-usage-audit.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(audit[0]));writer.writeheader();writer.writerows(audit)
payload=dict(records=records,manifest=archive['manifest'],nodes=data['nodes'],family_candidates=family_candidates,usage_audit=audit)
(OUT/'data.js').write_text('const V3='+json.dumps(payload,ensure_ascii=False).replace('</','<\\/')+';',encoding='utf-8')
(OUT/'analysis.json').write_text(json.dumps(payload,ensure_ascii=False),encoding='utf-8')
(OUT/'app.js').write_text('\n'.join((ROOT/name).read_text(encoding='utf-8') for name in ['v3-app.js','v3-refine.js','v3-map-context.js']),encoding='utf-8')
(OUT/'style.css').write_text((ROOT/'v3-style.css').read_text(encoding='utf-8')+'\n'+(ROOT/'v3-refine.css').read_text(encoding='utf-8'),encoding='utf-8')
home=(ROOT/'v3-index.html').read_text(encoding='utf-8')
for url,local in [('https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.css','maplibre-gl.css'),('https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.js','maplibre-gl.js'),('https://unpkg.com/@maplibre/maplibre-gl-leaflet@0.0.22/leaflet-maplibre-gl.js','leaflet-maplibre-gl.js'),('https://unpkg.com/vis-network@9.1.9/dist/vis-network.min.js','vis-network.min.js')]:home=home.replace(url,'december-2026/assets/'+local)
home=home.replace('Source collections and destinations','Origins and destinations across sources').replace('Only destinations / surnames attested in multiple sources','Only links involving shared places / surnames')
home=home.replace('Its links connect the collection (or a surname) to recorded workplaces and residences.','Its links connect the recorded or simplified origin to a workplace/residence; in the surname view, they connect a surname to that locality.')
home=re.sub(r'<p><strong>What does Transylvania mean here\?</strong>.*?</p>','',home,flags=re.S)
home=home.replace('<aside id="detail"','<section id="data-usage" class="unmapped"></section><aside id="detail"')
home=home.replace('<button id="fit">Fit map</button>','<label><input id="context-layer" type="checkbox"> Show Transylvanian workplace / residence evidence (not deaths)</label><button id="fit">Fit map</button>')
for asset in ['app.js','data.js','style.css']:home=home.replace('v3/'+asset+'"','v3/'+asset+'?v=map-review-20261210"')
(DOC/'index.html').write_text(home,encoding='utf-8')
print('Records',len(records),'mapped death records',sum(bool(r['destination_coords']) for r in records if r['corpus']!='Transylvania'))
print('Cross-source named-relative candidates',len(family_candidates))
print('Simplified origins applied',len(changes))
