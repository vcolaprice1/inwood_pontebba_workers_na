from pathlib import Path
import json,re,shutil,os
ROOT=Path(__file__).resolve().parents[1]
IN_REPO=(ROOT/'docs/december-2026').exists()
REPO=ROOT if IN_REPO else ROOT/'work/network_dec2026_publish'
MAP=Path(os.environ['INWOOD_MAP_REPO']) if os.environ.get('INWOOD_MAP_REPO') else None if IN_REPO else ROOT/'work/map_dec2026_publish'
SOURCE=ROOT/('scripts' if IN_REPO else 'work');DEST=REPO/'docs/december-2026'
archive=json.loads((DEST/'data/full_archive.json').read_text(encoding='utf-8'))
page=(SOURCE/'full-dataset.html').read_text(encoding='utf-8').replace('__ARCHIVE__',json.dumps(archive,ensure_ascii=False).replace('</','<\\/'))
if any(r['corpus']=='Dogna' for r in archive['records']):
 page=page.replace('<option>Moggio</option>','<option>Moggio</option><option>Dogna</option>').replace('Pontebba, Moggio Udinese and the Transylvanian archives.','Pontebba, Moggio Udinese, Dogna and the Transylvanian archives.')
(DEST/'dataset.html').write_text(page,encoding='utf-8')
for name in ['research-runtime.js','full-dataset-runtime.js']:shutil.copy2(SOURCE/name,DEST/'assets'/name)
for name in ['index.html','map.html']:
 p=DEST/name;s=p.read_text(encoding='utf-8')
 if name=='map.html' and 'assets/austriahungary-lands.js' not in s:s=s.replace('<script src="assets/europe1900.js"></script>','<script src="assets/europe1900.js"></script><script src="assets/austriahungary-lands.js"></script>')
 a=s.index('<div class="key">');b=s.index('</div>',a)+6
 s=s[:a]+'''<div class="key"><span class="swatch" style="background:#8DB9F4"></span>Origin / birthplace<br><span class="swatch" style="background:#D65F5F"></span>Death place / residence / workplace<br><span class="swatch" style="background:#7A5195"></span>Both origin and destination<br><span class="swatch" style="background:#dca044"></span>Uncertain identification<br>Thick node border: evidence from multiple selected corpora.<br>Node size: weighted strength on the same scale for every place. Lines represent documented associations.</div>'''+s[b:]
 s=s.replace('#view{height:78vh;min-height:500px}','#view{height:78vh;min-height:500px;background:#fff}')
 s=s.replace('Political boundaries: Europe in 1900.','Political boundaries: Europe in 1900, overlaid with the crown lands of Austria-Hungary in 1910.')
 for old,new in [('Birth to death','Place of birth → place of death'),('Birth to residence','Place of birth → recorded residence'),('Residence to death','Recorded residence → place of death'),('Origin to workplace / residence','Place of origin → workplace or residence')]:s=s.replace('>'+old+'</option>','>'+new+'</option>')
 if name=='map.html' and 'Click a place to highlight' not in s:s=s.replace('<p id="stats"></p>','<p id="stats"></p><p><small>Click a place to highlight its connections and neighbours. Click the background or close the popup to restore all connections.</small></p>')
 s=re.sub(r'src="assets/research-runtime\.js(?:\?[^\"]*)?"','src="assets/research-runtime.js?v=opaque-selection-2"',s)
 p.write_text(s,encoding='utf-8')
if MAP:shutil.copytree(DEST,MAP/'december-2026',dirs_exist_ok=True)
rootmap=(DEST/'map.html').read_text(encoding='utf-8').replace('href="../index.html"','href="https://vcolaprice1.github.io/inwood_pontebba_workers_na/"')
rootmap=rootmap.replace('src="assets/','src="december-2026/assets/').replace('href="assets/','href="december-2026/assets/').replace('href="data/','href="december-2026/data/')
for name in ['index.html','dataset.html','report.html']:rootmap=rootmap.replace('href="'+name+'"','href="december-2026/'+name+'"')
rootmap=rootmap.replace('</aside>','<p><a href="legacy-map.html">Earlier Pontebba GIS, timeline and heatmap</a></p></aside>')
if MAP:(MAP/'index.html').write_text(rootmap,encoding='utf-8')
home=REPO/'docs/index.html';s=home.read_text(encoding='utf-8').replace('Search places and original toponyms, filter by corpus, country, relation and uncertainty, inspect source references and download your selection.','Search all 717 original archival observations, including names, occupations, family information, transcriptions and notes. Filter and export the complete records, with source columns preserved.').replace('Place repertory and documented relations','717 source observations · all original fields preserved')
s=re.sub(r'Search all \d+ original archival',f'Search all {len(archive["records"])} original archival',s)
s=re.sub(r'\d+ source observations · all original fields preserved',f'{len(archive["records"])} source observations · all original fields preserved',s)
if any(r['corpus']=='Dogna' for r in archive['records']):s=s.replace('Pontebba and Moggio civil registers','Pontebba, Moggio Udinese and Dogna civil registers').replace('Compare the three corpora','Compare the four corpora')
home.write_text(s,encoding='utf-8')
shutil.copy2(DEST/'data/full_archive.json',REPO/'inputs/december-2026/full_archive.json')
if not IN_REPO:
 for name in ['research-runtime.js','full-dataset.html','full-dataset-runtime.js','build_full_archive.py','finalize_research_corrections.py']:shutil.copy2(SOURCE/name,REPO/'scripts'/name)
print('Published working files updated. Primary records:',len(archive['records']))
