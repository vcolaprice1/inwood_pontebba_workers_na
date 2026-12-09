"""Build a separate interpretative release; never change source workbooks or v2."""
from pathlib import Path
import json,re,shutil,collections,unicodedata,hashlib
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
records=[]
for r in archive['records']:
 r=dict(r);italian=r['corpus']!='Transylvania';raworigin=r['birth_place'] if italian else r['origin_place']
 origin=raworigin or ({'Moggio':'Moggio Udinese'}.get(r['corpus'],r['corpus']) if italian else '')
 destination=r['death_place'] if italian else r['workplace_or_residence']
 a=match(origin);b=match(destination,r['current_country'] if italian else '')
 r.update(origin=origin,origin_basis='Explicit source field' if raworigin else 'Assumed from register municipality' if italian else 'Unknown',destination=destination,destination_type='Death place (plausible destination)' if italian else 'Recorded workplace/residence',origin_id=a['id'] if a else 'origin:'+norm(origin),destination_id=b['id'] if b else 'destination:'+norm(destination),origin_coords=a.get('coords') if a else None,destination_coords=b.get('coords') if b and not r['uncertain'] else None,destination_label=b['label'] if b else destination)
 if r.get('origin_correction_source'):r['origin_basis']='User-supplied simplified origin (column D); not necessarily birthplace'
 age=None
 try:age=float(r['age_years'])
 except (ValueError,TypeError):pass
 if age is None and (r['age_months'] or r['age_days']):age=0
 baby=bool(re.search(r'newborn|infant|neonat|stillborn|young child', ' '.join([destination,r['occupation'],r['notes']]),re.I))
 child=baby or (age is not None and age<18)
 same=a and b and a['id']==b['id']
 locally_born=child and (same or (not italian and baby and bool(re.search(r'date of birth',r['notes'],re.I))))
 r['life_stage']='Child born at recorded destination' if locally_born else 'Child / infant (under 18)' if child else 'Adult (18+)' if age is not None and age>=18 else 'Age unknown'
 if r['uncertain']:r['destination_id']='uncertain:'+r['record_id']
 r['destination_usable']=bool(destination) and not bool(re.search(r'newborn|infant|young child|not applicable|not recorded|\(1912\);',destination,re.I))
 r['surname_key']=norm(r['surname'])
 occ=norm(r['occupation'])
 r['occupation_group']='Forestry / timber' if re.search(r'bosc|forest|woodcutt|sawmill|legnai|carbona|lumber',occ) else 'Construction / stonework' if re.search(r'murator|mason|costruz|construct|tagliapiet|scalpell|stone|edil',occ) else 'Unknown / not applicable' if occ in ['', 'not applicable','not recorded'] else 'Other recorded occupation'
 r['region_group']=r['region'] or ('Not specified (Transylvanian archive)' if not italian else 'Not specified')
 records.append(r)
people=collections.defaultdict(list)
for r in records:
 if r['surname'] and r['name']:people[norm(r['surname']+' '+r['name'])].append(r)
family_candidates=[]
for r in records:
 for role,full in [('mother',' '.join([r['mother_surname'],r['mother_name']])),('spouse',' '.join([r['spouse_surname'],r['spouse_name']]))]:
  if not (r[role+'_surname'] and r[role+'_name']):continue
  for other in people[norm(full)]:
   if other['corpus']!=r['corpus']:family_candidates.append(dict(record=r['record_id'],candidate=other['record_id'],role=role,name=full,status='Exact-name candidate only; identity and chronology require review'))
payload=dict(records=records,manifest=archive['manifest'],nodes=data['nodes'],family_candidates=family_candidates)
(OUT/'data.js').write_text('const V3='+json.dumps(payload,ensure_ascii=False).replace('</','<\\/')+';',encoding='utf-8')
(OUT/'analysis.json').write_text(json.dumps(payload,ensure_ascii=False),encoding='utf-8')
(OUT/'app.js').write_text((ROOT/'v3-app.js').read_text(encoding='utf-8')+'\n'+(ROOT/'v3-refine.js').read_text(encoding='utf-8'),encoding='utf-8')
(OUT/'style.css').write_text((ROOT/'v3-style.css').read_text(encoding='utf-8')+'\n'+(ROOT/'v3-refine.css').read_text(encoding='utf-8'),encoding='utf-8')
home=(ROOT/'v3-index.html').read_text(encoding='utf-8')
for url,local in [('https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.css','maplibre-gl.css'),('https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.js','maplibre-gl.js'),('https://unpkg.com/@maplibre/maplibre-gl-leaflet@0.0.22/leaflet-maplibre-gl.js','leaflet-maplibre-gl.js'),('https://unpkg.com/vis-network@9.1.9/dist/vis-network.min.js','vis-network.min.js')]:home=home.replace(url,'december-2026/assets/'+local)
home=home.replace('Source collections and destinations','Origins and destinations across sources').replace('Only destinations / surnames attested in multiple sources','Only links involving shared places / surnames')
home=home.replace('Its links connect the collection (or a surname) to recorded workplaces and residences.','Its links connect the recorded or simplified origin to a workplace/residence; in the surname view, they connect a surname to that locality.')
for asset in ['app.js','data.js','style.css']:home=home.replace('v3/'+asset+'"','v3/'+asset+'?v=place-network-1"')
(DOC/'index.html').write_text(home,encoding='utf-8')
print('Records',len(records),'mapped death records',sum(bool(r['destination_coords']) for r in records if r['corpus']!='Transylvania'))
print('Cross-source named-relative candidates',len(family_candidates))
print('Simplified origins applied',len(changes))
