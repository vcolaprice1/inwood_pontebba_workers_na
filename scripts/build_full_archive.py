from pathlib import Path
import json,datetime,csv,importlib.util,hashlib,os
import openpyxl
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/december-2026' if (ROOT/'docs/december-2026').exists() else ROOT/'work/network_dec2026_publish/docs/december-2026'
BASE=Path(os.environ.get('INWOOD_SOURCE_DATA',r'D:\Doc\Università\UNITO\INWOOD\GIS\Network Analysis'))
FILES=[('Pontebba',BASE/'020726/riv030726_Pontebba Stato civile Morti.xlsx','Foglio1',2),('Moggio',BASE/'122026/Moggio Udinese Stato civile Morti.xlsx','Data Entry',6),('Transylvania',BASE/'122026/Wood Workers in Transylvania_03.12.2026.xlsx','All data',2),('Dogna',BASE/'122026/Dogna Stato civile Morti (1).xlsx','Data Entry',6)]
def val(v):
 if isinstance(v,(datetime.datetime,datetime.date)):return v.isoformat()
 return v
def txt(v):return '' if v is None else str(val(v)).strip()
records=[];raw_columns=[];manifest=[]
COMMON=['record_id','corpus','source_file','sheet','row','register','entry','surname','name','alias','gender','age_years','age_months','age_days','birth_place','origin_place','residence','workplace_or_residence','death_place','origin_region','region','subregion','current_country','occupation','civil_status','father_name','mother_surname','mother_name','spouse_surname','spouse_name','religion','registration_date','death_date','event_year','event_month','event_day','arrival_field','departure_field','cause_of_death','issued_by','institution','documentary_source','death_notification_source','transcription','notes','uncertain','highlighted_cells']
for corpus,path,sheet,start in FILES:
 wb=openpyxl.load_workbook(path,data_only=False);cached=openpyxl.load_workbook(path,data_only=True);ws=wb[sheet];cv=cached[sheet];n=0
 if corpus in ['Moggio','Dogna']:
  labels=['Row number','Register','Entry','Registration date','Death notification source','Death date','Year','Month','Day','Surname','Name','Alias','Gender','Age years','Age months','Age days','Birthplace','Residence','Death place','Region','Subregion','Current country','Cause of death','Occupation','Civil status','Father name','Mother surname','Mother name','Spouse surname','Spouse name','Religion','Issued by','Institution','Source','Transcription','Notes']
 else:labels=[txt(c.value) or 'Unnamed column' for c in ws[1]]
 for row in ws.iter_rows(min_row=start):
  v=[c.value for c in cv[row[0].row]];r=row[0].row
  if corpus in ['Moggio','Dogna'] and not any(v[i-1] is not None for i in [2,3,10,11,17,18,19]):continue
  if corpus not in ['Moggio','Dogna'] and not any(x is not None for x in v):continue
  n+=1;raw={};highlights=[];formulas={};comments={}
  for i,c in enumerate(row):
   key=corpus+' | '+c.column_letter+' | '+labels[i]
   if key not in raw_columns:raw_columns.append(key)
   raw[key]=val(c.value)
   if c.data_type=='f':formulas[key]=dict(formula=c.value,cached=val(v[i]))
   if c.fill.patternType and c.value is not None:highlights.append(c.coordinate)
   if c.comment:comments[c.coordinate]=c.comment.text
  rec={k:'' for k in COMMON};rec.update(record_id=corpus+'-'+str(r),corpus=corpus,source_file=path.name,sheet=sheet,row=r,raw=raw,formula_values=formulas,cell_comments=comments,highlighted_cells='; '.join(highlights))
  if corpus in ['Pontebba','Moggio','Dogna']:
   # Column positions are explicit because repeated names and multirow headers
   # in the originals must not overwrite one another.
   mapping=({'register':0,'entry':1,'registration_date':2,'death_notification_source':3,'death_date':4,'event_year':5,'event_month':6,'event_day':7,'surname':8,'name':9,'alias':10,'gender':11,'age_years':12,'age_months':13,'age_days':14,'birth_place':15,'residence':20,'death_place':25,'region':26,'subregion':27,'current_country':28,'cause_of_death':33,'occupation':34,'civil_status':35,'father_name':36,'mother_surname':37,'mother_name':38,'spouse_surname':39,'spouse_name':40,'religion':41,'issued_by':42,'institution':43,'documentary_source':44,'transcription':45,'notes':46} if corpus=='Pontebba' else {'register':1,'entry':2,'registration_date':3,'death_notification_source':4,'death_date':5,'event_year':6,'event_month':7,'event_day':8,'surname':9,'name':10,'alias':11,'gender':12,'age_years':13,'age_months':14,'age_days':15,'birth_place':16,'residence':17,'death_place':18,'region':19,'subregion':20,'current_country':21,'cause_of_death':22,'occupation':23,'civil_status':24,'father_name':25,'mother_surname':26,'mother_name':27,'spouse_surname':28,'spouse_name':29,'religion':30,'issued_by':31,'institution':32,'documentary_source':33,'transcription':34,'notes':35})
   for k,i in mapping.items():rec[k]=txt(v[i])
   geo=[15,25,26,27,28] if corpus=='Pontebba' else [16,18,19,20,21]
   rec['uncertain']=any(row[i].fill.patternType for i in geo)
  else:
   for k,i in {'documentary_source':0,'surname':1,'name':2,'origin_place':3,'origin_region':6,'workplace_or_residence':7,'occupation':10,'arrival_field':11,'departure_field':12,'notes':13}.items():rec[k]=txt(v[i])
   rec['uncertain']=any(x in (rec['origin_place']+' '+rec['workplace_or_residence']).lower() for x in ['?','uncertain','perhaps','possibly'])
  records.append(rec)
 manifest.append(dict(corpus=corpus,file=path.name,sheet=sheet,rows=n,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),columns=len(labels)))
data=dict(records=records,columns=COMMON,raw_columns=raw_columns,manifest=manifest)
(OUT/'data/full_archive.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
with (OUT/'data/full_archive.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(COMMON+raw_columns)
 for r in records:w.writerow([r.get(k,'') for k in COMMON]+[r['raw'].get(k,'') for k in raw_columns])
converter=ROOT/'convert_europe_1900_shapefile.py'
if not converter.exists():converter=ROOT/'scripts/shapefile_convert.py'
spec=importlib.util.spec_from_file_location('shapeconvert',converter);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
geo=Path(os.environ.get('INWOOD_HISTORICAL_BASEMAPS',r'D:\Doc\Università\UNITO\INWOOD\GIS\Historical Basemaps'))
for source,target,variable,tolerance in [(geo/'Europe_1900-2003/01 Europe Main/EU_1900_rect.shp','europe1900.js','json_Europe_1900',1000),(geo/'Austro-Hungarian Empire 1910/Austro_Hungarian_Empire_Lands.shp','austriahungary-lands.js','json_AustriaHungary_Lands',100)]:
 result=module.convert(source,OUT/'assets'/target,variable,tolerance);print(target,len(result['features']))
print(json.dumps(manifest,ensure_ascii=False));print('Total records',len(records),'raw columns',len(raw_columns))
