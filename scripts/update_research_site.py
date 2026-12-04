from pathlib import Path
import json,re,shutil,urllib.request
ROOT=Path(__file__).resolve().parents[1]
IN_REPO=(ROOT/'docs/december-2026').exists() and (ROOT/'scripts/research-runtime.js').exists()
REPO=ROOT if IN_REPO else ROOT/'work/network_dec2026_publish'
MAP=ROOT/'work/map_dec2026_publish' if not IN_REPO else None
SOURCE=ROOT/('scripts' if IN_REPO else 'work')
release=REPO/'docs/december-2026'
page=(release/'index.html').read_text(encoding='utf-8')
payload=re.search(r'const DATA=(.*?);\s*const MAP_MODE=',page,re.S).group(1)
data=json.loads(payload)
source_dir=Path(r'D:\Doc\Università\UNITO\INWOOD\GIS\Network Analysis\122026')
if source_dir.exists():
 import openpyxl
 def txt(v):return '' if v is None else str(v).strip()
 observations=[]
 for source,name,sheet,start in [('Moggio','Moggio Udinese Stato civile Morti.xlsx','Data Entry',6),('Transylvania','Wood Workers in Transylvania_03.12.2026.xlsx','All data',2)]:
  ws=openpyxl.load_workbook(source_dir/name,data_only=True)[sheet]
  for row in ws.iter_rows(min_row=start):
   v=[c.value for c in row];r=row[0].row
   if source=='Moggio' and not any(v[i-1] is not None for i in [2,3,10,11,17,18,19]):continue
   if source=='Transylvania' and not any(x is not None for x in v):continue
   ids=[n['id'] for n in data['nodes'] if source+' row '+str(r) in n['refs']]
   uncertain=any(n['status']=='uncertain' for n in data['nodes'] if n['id'] in ids)
   if source=='Moggio':
    obs=dict(source=source,row=r,surname=txt(v[9]),name=txt(v[10]),origin=txt(v[16]),destination=' | '.join(filter(None,[txt(v[17]),txt(v[18])])),occupation=txt(v[23]),date_evidence='Death: '+(txt(v[5]) or txt(v[6])),source_reference='Moggio civil death register '+txt(v[1])+', entry '+txt(v[2]),country=txt(v[21]),notes=txt(v[35]),node_ids=ids,uncertain=uncertain)
   else:
    obs=dict(source=source,row=r,surname=txt(v[1]),name=txt(v[2]),origin=txt(v[3]),destination=txt(v[7]),occupation=txt(v[10]),date_evidence='Arrival field: '+txt(v[11])+' | Departure field: '+txt(v[12]),source_reference=txt(v[0]),country='',notes=txt(v[13]),node_ids=ids,uncertain=uncertain)
   observations.append(obs)
 data['observations']=observations
elif not data.get('observations'):
 cached=REPO/'inputs/december-2026/observations.json'
 data['observations']=json.loads(cached.read_text(encoding='utf-8')) if cached.exists() else []
(REPO/'inputs/december-2026/observations.json').write_text(json.dumps(data['observations'],ensure_ascii=False,indent=2),encoding='utf-8')
(release/'data/observations.json').write_text(json.dumps(data['observations'],ensure_ascii=False,indent=2),encoding='utf-8')
payload=json.dumps(data,ensure_ascii=False).replace('</','<\\/')
def get(url):
 return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
style=json.loads(get('https://tiles.openfreemap.org/styles/liberty'))
layers=[dict(id='background',type='background',paint={'background-color':'#ffffff'})]
for layer in style['layers']:
 if layer.get('source-layer') not in ['landcover','water','waterway'] or layer['type'] not in ['fill','line']:continue
 l=dict(layer);paint=dict(l.get('paint',{}))
 for key in list(paint):
  if key.endswith('-color'):paint[key]='#dce6e9' if l['source-layer'] in ['water','waterway'] else '#e9eee8'
 l['paint']=paint;layers.append(l)
natural=dict(version=8,name='OSM natural features — white',sources={'openmaptiles':style['sources']['openmaptiles']},layers=layers)
(release/'assets/natural-style.json').write_text(json.dumps(natural,ensure_ascii=False),encoding='utf-8')
for name,url in [
 ('maplibre-gl.js','https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.js'),
 ('maplibre-gl.css','https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.css'),
 ('leaflet-maplibre-gl.js','https://unpkg.com/@maplibre/maplibre-gl-leaflet@0.0.22/leaflet-maplibre-gl.js')]:
 (release/'assets'/name).write_bytes(get(url))
if MAP:shutil.copy2(MAP/'data/Europe_1900.js',release/'assets/europe1900.js')
shutil.copy2(SOURCE/'research-runtime.js',release/'assets/research-runtime.js')
template=(SOURCE/'december_explorer.html').read_text(encoding='utf-8')
template=template.replace('INWOOD | Integrated place network, December 2026','INWOOD | Forestry labour mobility across the timber frontier')
template=template.replace('<h1>Integrated place network</h1><p>Pontebba · Moggio Udinese · Transylvanian archives | December 2026</p>','<h1>Forestry labour mobility across the timber frontier</h1><p>Eastern Alps · Central and Eastern Europe · Transylvanian industrial settlements</p>')
template=template.replace('<option value="all">All documented relations</option>','<option value="primary">Birth–death and origin–workplace relations</option><option value="all">All documented relations</option>')
template=template.replace('Node size: weighted strength. Arrows: documented relation direction.','Node size: weighted strength in the selected evidence (same scale for every place). Shared nodes are identified from the selected corpora. Lines show documented associations, not reconstructed journeys.')
template=template.replace('<a href="data/nodes.csv" download>Nodes CSV</a>','<a href="dataset.html">Explore dataset</a> · <a href="data/nodes.csv" download>Nodes CSV</a>')
template=template.replace('</aside>','<details><summary>Places awaiting coordinates</summary><p id="unmapped"></p></details><p><small>Natural OSM features describe the present-day physical landscape. Political boundaries: Europe in 1900. Historical forests are not reconstructed by this basemap.</small></p></aside>')
template=template.replace('</head>','<link rel="stylesheet" href="assets/maplibre-gl.css"><style>.place-label{font-size:14px;font-weight:bold;background:rgba(255,255,255,.9);border:0;box-shadow:none}</style></head>')
template=re.sub(r'const \$=id=>.*?</script>',r'</script><script src="assets/research-runtime.js"></script>',template,flags=re.S)
template=template.replace('<script src="ASSET_JS"></script>','<script src="ASSET_JS"></script>__MAP_ASSETS__')
for mode,name in [(False,'index.html'),(True,'map.html')]:
 assets='<script src="assets/maplibre-gl.js"></script><script src="assets/leaflet-maplibre-gl.js"></script><script src="assets/europe1900.js"></script>' if mode else ''
 s=template.replace('__DATA__',payload).replace('__MAP_MODE__',str(mode).lower()).replace('INDEX_URL','../index.html').replace('OTHER_URL','index.html' if mode else 'map.html').replace('OTHER_LABEL','Open network graph' if mode else 'Open weighted map').replace('ASSET_JS','https://unpkg.com/leaflet@1.9.4/dist/leaflet.js' if mode else 'assets/vis-network.min.js').replace('__MAP_ASSETS__',assets)
 (release/name).write_text(s,encoding='utf-8')
dataset=(SOURCE/'dataset-browser.html').read_text(encoding='utf-8').replace('__DATA__',payload)
dataset=dataset.replace('<option value="nodes">Place repertory</option>','<option value="nodes">Place repertory</option><option value="records">Source observations — new corpora</option>')
dataset=dataset.replace('<label>Search<input','<label>Occupation<select id="occupation"><option value="all">All occupations</option></select></label><label>Search<input')
dataset=dataset.replace('Personal names are not required for this place-based dataset.','The source observations view preserves recorded names and occupations. Arrival/departure fields may describe births or deaths; they are not automatically migration dates.')
dataset=re.sub(r'const \$=id=>.*?</script>',r'</script><script src="assets/dataset-runtime.js"></script>',dataset,flags=re.S)
shutil.copy2(SOURCE/'dataset-runtime.js',release/'assets/dataset-runtime.js')
(release/'dataset.html').write_text(dataset,encoding='utf-8')
home=REPO/'docs/index.html';s=home.read_text(encoding='utf-8')
s=re.sub(r'<div style="position:relative;z-index:2000;[^>]*><a[^>]*>December 2026 update:.*?</a></div>','',s)
s=s.replace('Pontebba Workers Network Analysis','Forestry Labour Mobility across the Timber Frontier')
s=s.replace('Interactive network and cartographic visualisations of the Pontebba death records.','Places, skills and documented connections between the Eastern Alps and Transylvanian forestry settlements.')
s=re.sub(r'(<h1>.*?</h1>)\s*<p>.*?</p>',r'\1<p>Tracing the mobility of workers and families from the Eastern Alps to Central and Eastern Europe, with a focus on Transylvanian forestry settlements and the skills required for timber extraction, processing and transport.</p>',s,count=1,flags=re.S)
s=s.replace('''The three network graphs provide complementary views of the same source
        material. The cartographic interface offers a spatial reading of the
        workers' origins and destinations.''','''Explore the evidence from the Pontebba and Moggio civil registers alongside the Transylvanian archives. Read the network through its places of origin, documented workplaces and receiving communities. The earlier Pontebba graphs remain available below for comparison.''')
cards='''<article class="card"><span class="eyebrow">Documentary evidence</span><h3>Explore the dataset</h3><p>Search places and original toponyms, filter by corpus, country, relation and uncertainty, inspect source references and download your selection.</p><div class="stats">Place repertory and documented relations</div><a class="button" href="december-2026/dataset.html">Browse and filter data</a></article>
<article class="card"><span class="eyebrow">Integrated network</span><h3>Places across the timber frontier</h3><p>Compare the three corpora, identify shared places and examine weighted connections between origins, residences, workplaces and death places.</p><div class="stats">Weights represent documentary attestations</div><a class="button" href="december-2026/index.html">Explore the integrated graph</a></article>
<article class="card map-card"><span class="eyebrow">Geographic analysis</span><h3>Labour mobility and receiving communities</h3><p>A weighted map with a natural OSM background and Europe in 1900. Explore multiple centres and the convergence of evidence between departure and arrival regions.</p><div class="stats">Comparable node sizes across all places</div><a class="button" href="https://vcolaprice1.github.io/inwood_workers/">Open the weighted map</a></article>'''
s=s.replace(cards,'')
s=s.replace('<section class="visualisations" aria-label="Available visualisations">','<section class="visualisations" aria-label="Available visualisations">'+cards)
s=s.replace('<h3>Full birth–death network</h3>','<h3>Pontebba: full birth–death network</h3>').replace('<h3>Recurrent relations</h3>','<h3>Pontebba: recurrent relations</h3>').replace('<h3>Deaths outside Italy</h3>','<h3>Pontebba: deaths outside Italy</h3>')
s=re.sub(r'<article class="card map-card">\s*<span class="eyebrow">Cartographic visualisation</span>.*?</article>','',s,flags=re.S)
s=s.replace('''Directed edges connect recorded places of birth to recorded places of
        death.''','''Typed edges distinguish birth–death, birth–residence, residence–death and origin–workplace/residence associations.''')
home.write_text('\n'.join(line.rstrip() for line in s.splitlines())+'\n',encoding='utf-8')
if not MAP:
 print('Research portal regenerated. Copy docs/december-2026 into the map repository to synchronise the geographic release.')
 raise SystemExit(0)
# Keep the full original GIS available, and make the weighted multicorpus map the main view.
archive=MAP/'legacy-map.html'
if not archive.exists():shutil.copy2(MAP/'index.html',archive)
archive_text=archive.read_text(encoding='utf-8');archive_text=re.sub(r'<div style="position:relative;z-index:2000;[^>]*><a[^>]*>December 2026 update:.*?</a></div>','',archive_text);archive.write_text(archive_text,encoding='utf-8')
shutil.copytree(release,MAP/'december-2026',dirs_exist_ok=True)
rootmap=(release/'map.html').read_text(encoding='utf-8')
rootmap=rootmap.replace('href="../index.html"','href="https://vcolaprice1.github.io/inwood_pontebba_workers_na/"')
rootmap=rootmap.replace('src="assets/','src="december-2026/assets/').replace('href="assets/','href="december-2026/assets/').replace('href="data/','href="december-2026/data/')
for name in ['index.html','dataset.html','report.html']:rootmap=rootmap.replace('href="'+name+'"','href="december-2026/'+name+'"')
rootmap=rootmap.replace('</aside>','<p><a href="legacy-map.html">Earlier Pontebba GIS, timeline and heatmap</a></p></aside>')
(MAP/'index.html').write_text(rootmap,encoding='utf-8')
print('Created dataset browser, weighted map, natural basemap and revised research portal.')
