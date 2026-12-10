"""Documented review of remaining places, 10 December 2026.
Run against the existing analysis export, then run build_v3.py.
Municipality reference points do not assert factory/building locations.
"""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
DOC=ROOT.parents[1]/'docs/v3'
records=json.loads((DOC/'analysis.json').read_text(encoding='utf-8'))['records']
p=ROOT/'geocoding-review.json';review=json.loads(p.read_text(encoding='utf-8'))
replaced={'Moggio-124','Moggio-211'}|{r['record_id'] for r in records if r['corpus']=='Transylvania'}
for e in review:
 if e['field']=='destination':e['record_ids']=[rid for rid in e['record_ids'] if rid not in replaced]
review=[e for e in review if e['record_ids']]
def entry(rid,label,coords,country,status,reason,sources,**kw):
 review.append(dict(record_ids=[rid],field='destination',identified_name=label,coordinates=coords,country_code=country,status=status,precision='Municipality / parish reference; exact site not located' if status=='approximate' else 'Settlement representative point' if coords else 'Not assigned',reason=reason,sources=sources,review_date='2026-12-10',**kw))
parish='https://www.salzkammergut.graz-seckau.at/dl/OOluJmMJkKMkMJqx4KJK/Pfarrerliste_pdf'
for rid,priest,dates in [('Moggio-124','Simon Hammer','1868–1892 (certificate 1890)'),('Moggio-211','Anton Marx','1892–1912 (certificate 1898)')]:
 entry(rid,'Bad Aussee',[47.61000,13.78278],'at','identified',f'The parish chronology identifies {priest} as priest of Aussee in {dates}, matching the named signatory in the original transcript. Aussel/Ansee are reconciled to Aussee, now Bad Aussee. Parish/town reference point, not the precise death address.',[parish,'https://de.wikipedia.org/wiki/Bad_Aussee'])
places={
 'gelence':('Gelence / Ghelința',[45.950,26.233],['https://en.wikipedia.org/wiki/Ghelin%C8%9Ba','https://www.gelence.info/hu/fooldal-2/bemutatkozas/gazdasag-es-megelhetes','https://neptanc.ro/egyuttesek/zernyealji-neptancegyuttes/']),
 'talmaciu':('Nagytalmács / Tălmaciu',[45.66667,24.26111],['https://en.wikipedia.org/wiki/T%C4%83lmaciu','https://www.varak.hu/latnivalo/index/3232-Nagytalmacs-templom/']),
 'rau':('Riuszád / Râu Sadului',[45.61667,24.06667],['https://www.geonames.org/668809/rau-sadului.html','https://riusadului.ro/info/prezentare/']),
 'rasinari':('Resinár / Rășinari',[45.700,24.067],['https://en.wikipedia.org/wiki/R%C4%83%C8%99inari']),
 'sadu':('Czód / Sadu',[45.667,24.183],['https://en.wikipedia.org/wiki/Sadu','https://www.kia.hu/kiakonyvtar/konyvtar/erdely/erdstat/hnevtar.pdf']),
 'vestem':('Vesztény / Veștem',[45.71806,24.23864],['https://mapcarta.com/13671726','https://biblioteca-digitala.ro/reviste/COLLEGIUM-MEDIENSE/09_COLLEGIUM-MEDIENSE-IX-2019.pdf'])}
events={}
for r in records:
 if r['corpus']!='Transylvania':continue
 rid=r['record_id'];name=r['destination']
 if rid=='Transylvania-45':
  events[rid]=[dict(label=places[k][0],coords=places[k][1],year=year,sources=places[k][2],precision='Municipality reference; factory address unlocated',kind='Recorded workplace/residence') for k,year in [('sadu',1912),('talmaciu',1914)]]
  entry(rid,name,None,'ro','multiple dated localities','Two explicit dated attestations (Sadu 1912; Talmaciu 1914) are mapped separately in the optional layer. No direct journey between them is inferred. The network still excludes the compound field pending event-level modelling.',places['sadu'][2]+places['talmaciu'][2],preserve_place_id=True)
  continue
 if not r['destination_usable']:
  entry(rid,name,None,'','unresolved','Destination field gives only age/status (newborn/infant/child), not a geographic destination. A parish register title alone is not proof of the birth address. Retained in the archive; no invented migration endpoint.',[],preserve_place_id=True)
  continue
 if name.startswith('Szászsebes'):continue # already located in the original repertory
 key='gelence' if name.startswith(('Gelence','Gelencze')) else 'talmaciu' if name.startswith('Nagytalmács') else 'rau' if 'Riuszád' in name or name.startswith('Rîul Sadului') else 'rasinari' if name.startswith('Resinár') else 'sadu' if name.startswith(('Cód','Czód')) else 'vestem' if name.startswith('Vesztény') else None
 assert key, 'Unreviewed Transylvanian destination: '+name
 label,coords,sources=places[key]
 note='Historical and modern locality names reconciled. This is a municipal reference point, NOT a geolocated factory, mountain, colony or historical house number. The full source place string and network site identity are preserved.'
 if key=='gelence':note+=' Zernye and Putna/Mikes are distinct outlying sites; they must not be interpreted as the village centre or as one industrial establishment.'
 if any(t in name for t in ['Mountain','?','Resinár (Rășinari)-']):note+=' Detailed sublocality/compound attribution remains unresolved; use only at the broader locality scale.'
 entry(rid,label,coords,'ro','approximate',note,sources,preserve_place_id=True,preserve_label=True,map_label=label+' (municipal reference)')
(ROOT/'map-context-events.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')
p.write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf-8')
print('Updated geocoding entries',len(review),'dated context records',len(events))
