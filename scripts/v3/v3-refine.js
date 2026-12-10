// Presentation refinements. Original records and the version-2 snapshot stay unchanged.
const regionNames={'Alta Austria':'Upper Austria','Alta Franconia':'Upper Franconia','Banato':'Banat','Basilea':'Basel','Bassa Austria':'Lower Austria','Basso Reno':'Lower Rhine','Baviera':'Bavaria','Bjelovar e Bilogora':'Bjelovar-Bilogora','Boemia meridionale':'South Bohemia','Bosnia Centrale':'Central Bosnia','Bosnia centrale':'Central Bosnia','Bucovina':'Bukovina','Carinzia':'Carinthia','Costantina':'Constantine','Damasco':'Damascus','Dubrigia':'Dobruja [source: Dubrigia]','Emilia Romagna':'Emilia-Romagna','Erzegovina-Narenta':'Herzegovina-Neretva','Galizia':'Galicia','Glarona':'Glarus',"Homel'":'Gomel',"Ivano-Frankivs'k":'Ivano-Frankivsk','Jambol':'Yambol','Leopoli':'Lviv','Litorale-Carso':'Coastal–Karst','Litoraneo-montana':'Primorje-Gorski Kotar','Lombardia':'Lombardy','Macedonia Centrale':'Central Macedonia','Mar Rosso Settentrionale':'Northern Red Sea','Moldavia':'Moldavia','Oltredrava':'Drava','Parigi':'Paris','Pazardžik':'Pazardzhik','Pensilvania':'Pennsylvania','Piccola Polonia':'Lesser Poland','Piemonte':'Piedmont','Plzeň':'Pilsen','Požega e Slavonia':'Požega-Slavonia','Puglia':'Apulia','Renania Settentrionale-Vestfalia':'North Rhine-Westphalia','Rutenia subcarpatica':'Subcarpathian Ruthenia','Salisburghese':'Salzburg','San Gallo':'St Gallen','Serbia Centrale':'Central Serbia','Serbia centrale':'Central Serbia','Sicilia':'Sicily','Sigilia':'Unresolved region [source: Sigilia]','Slovenia centrale':'Central Slovenia','Stiria':'Styria',"Ternopil'":'Ternopil','Tirolo':'Tyrol','Transcarpazia':'Transcarpathia','Transdanubio occidentale':'Western Transdanubia','Transilvania':'Transylvania','Ungheria Settentrionale':'Northern Hungary','Užhorod':'Uzhhorod','Valcanale':'Canal Valley','Venezia Giulia':'Julian March','Zagabria':'Zagreb','Zurigo':'Zurich','Černivci':'Chernivtsi'};
const regionEnglish=r=>regionNames[r]||r;
const municipalNames={Pontebba:'Pontebba',Dogna:'Dogna',Moggio:'Moggio Udinese'};
const municipalNodes=Object.fromEntries(Object.entries(municipalNames).map(([c,label])=>[c,V3.nodes.find(n=>n.label===label&&n.coords)]));
const swatch=(color,label,shape='circle')=>`<span class="legend-item"><i class="swatch ${shape}" style="background:${color}"></i>${esc(label)}</span>`;
let mapMarkers=[],mapBounds=[];
// Fixed pixel scale: identical record counts have identical widths in every filter.
function mapLineWidth(n){return Math.min(7.5,1.3+1.4*Math.log2(1+Math.max(1,n)));}
const originalShowRecords=showRecords;
showRecords=function(ids){if(view==='archive')return;originalShowRecords(ids);$('detail').hidden=false;$('detail').innerHTML='<div class="evidence-heading"><h3>Records supporting your selection</h3><button id="close-evidence">Close</button></div><p>These are the original records behind the selected point, line or network node. They are not excluded or unused connections. Open a record to inspect its fields and source reference.</p>'+$('detail').innerHTML;$('close-evidence').onclick=()=>{$('detail').hidden=true};};
const originalTables=tables;
const showRecordsBeforeGeocoding=showRecords;
showRecords=function(ids){showRecordsBeforeGeocoding(ids);if(view==='archive')return;const reviewed=[...new Set(ids)].map(id=>recordIndex[id]).filter(r=>r&&(r.destination_geocoding||r.origin_geocoding));if(reviewed.length)$('detail').innerHTML+='<section><h3>Geographic identifications</h3><p>Original fields are unchanged. Coordinates represent the stated geographic precision, not a verified death address.</p>'+reviewed.map(r=>['origin','destination'].filter(f=>r[f+'_geocoding']).map(f=>{const g=r[f+'_geocoding'];return '<p><strong>'+esc(r.record_id)+' — '+f+': '+esc(r[f])+' → '+esc(g.identified_name)+'</strong><br>'+esc(g.status+'; '+g.precision)+'. '+esc(g.reason)+'<br>'+g.sources.map((url,i)=>'<a target="_blank" rel="noopener" href="'+esc(url)+'">Geographic source '+(i+1)+'</a>').join(' · ')+'</p>';}).join('')).join('')+'</section>';};
const showRecordsWithGeocoding=showRecords;
showRecords=function(ids){showRecordsWithGeocoding(ids);if(view!=='archive')$('close-evidence').onclick=()=>{$('detail').hidden=true};};
tables=function(){originalTables();$('tables').querySelectorAll('[data-record]').forEach(button=>{const span=document.createElement('span');span.textContent=button.textContent;button.replaceWith(span)});};
function mapEligible(r){return r.corpus!=='Transylvania'&&r.destination_usable&&($('map-source').value==='all'||r.corpus===$('map-source').value)&&(!$('outside').checked||(r.mapped_country_code?r.mapped_country_code!=='it':!['italia','italy'].includes(r.current_country.toLowerCase())));}
function baseFilter(ignoreRegion=false){const q=$('search').value.toLowerCase();return V3.records.filter(r=>($('source').value==='all'||r.corpus===$('source').value)&&(view!=='archive'||!$('column-value').value||String(r.raw[$('column').value]??'').toLowerCase().includes($('column-value').value.toLowerCase()))&&($('certainty').value==='all'||Boolean(r.uncertain)===($('certainty').value==='uncertain'))&&($('age').value==='all'||r.life_stage===$('age').value)&&($('occupation').value==='all'||r.occupation_group===$('occupation').value)&&(ignoreRegion||$('region').value==='all'||regionEnglish(r.region_group)===$('region').value)&&(!q||JSON.stringify(r.raw).toLowerCase().includes(q)));}
update=function(){
 const prior=$('region').value;
 const pool=baseFilter(true).filter(r=>view!=='map'||(mapEligible(r)&&r.destination_coords)||contextEligible(r));
 const values=[...new Set(pool.map(r=>regionEnglish(r.region_group)))].sort();
 $('region').innerHTML='<option value="all">All regions</option>'+values.map(r=>'<option>'+esc(r)+'</option>').join('');
 $('region').value=values.includes(prior)?prior:'all';
 filtered=baseFilter();$('detail').hidden=true;$('detail').innerHTML='';
 $('stats').textContent=(view==='map'?filtered.filter(mapEligible).length:filtered.length)+' archival records selected / '+V3.records.length+' total';
 if(view==='archive')tables();else if(view==='map')drawMap();else drawGraph();
};
initMap=function(){if(map)return;
 map=L.map('map').setView([46,20],5);
 for(const [name,z] of [['europe',350],['empire',360],['flows',410],['places',430],['origins',450]]){map.createPane(name);map.getPane(name).style.zIndex=z;}
 const natural=L.maplibreGL({style:new URL('december-2026/assets/natural-style.json',location.href).href,attribution:'© OpenStreetMap contributors · OpenFreeMap · OpenMapTiles'}).addTo(map);
 const europe=L.geoJSON(json_Europe_1900,{pane:'europe',interactive:false,style:{fillColor:'#fff',fillOpacity:1,color:'#111',weight:1}}).addTo(map);
 const empire=L.geoJSON(json_AustriaHungary_Lands,{pane:'empire',interactive:false,style:{fillColor:'#e1e7de',fillOpacity:1,color:'#40503d',weight:1.2}}).addTo(map);
 L.control.layers({'Natural OSM':natural},{'Europe 1900':europe,'Austria-Hungary lands 1910':empire}).addTo(map);
 const legend=L.control({position:'bottomright'});legend.onAdd=()=>{const el=L.DomUtil.create('div','map-legend');el.innerHTML='<strong>Collections and places</strong>'+Object.entries(municipalNames).map(([c,label])=>swatch(colors[c],label)).join('')+swatch('#40503d','Destination shared by collections')+swatch('#fff','Other recorded origin','ring')+'<hr>'+swatch('#555','Municipal collection centre','square')+'<small>Circles: death destinations; size = records.<br>Square centres stay visible in every filter.<br>Lines: origin → death place; colour = collection.<br>Dashed lines: assumed origin.<br>Click a centre to emphasise its collection.</small>';L.DomEvent.disableClickPropagation(el);return el;};legend.addTo(map);
 layer=L.layerGroup().addTo(map);map.on('click',()=>highlight(null));
};
highlight=function(id,corpus=null){
 mapLines.forEach(x=>{const active=corpus?x.corpus===corpus:!id||x.id===id; x.line.setStyle({opacity:active?.9:.07,weight:x.width});if(active)x.line.bringToFront();});
 const connectedCorpora=id?new Set(mapLines.filter(x=>x.id===id).map(x=>x.corpus)):null;
 mapMarkers.forEach(x=>{const active=corpus?x.corpora.includes(corpus):!id||(x.municipal?x.corpora.some(c=>connectedCorpora.has(c)):x.id===id);if(x.municipal||x.symbol)x.marker.setOpacity(active?1:.16);else x.marker.setStyle({opacity:active?1:.25,fillOpacity:active?.9:.2});});
};
drawMap=function(){
 initMap();map.invalidateSize();layer.clearLayers();mapLines=[];mapMarkers=[];mapBounds=[];
 const rs=filtered.filter(mapEligible),groups=new Map(),points=new Map(),origins=new Map();let mapped=0;
 rs.forEach(r=>{const key=[r.corpus,r.origin_id,r.destination_id].join('|');if(!groups.has(key))groups.set(key,[]);groups.get(key).push(r);});
 groups.forEach(gr=>{const r=gr[0];if(!r.destination_coords)return;mapped+=gr.length;const k=r.destination_id;mapBounds.push(r.destination_coords);if(!points.has(k))points.set(k,[]);points.get(k).push(...gr);
  if(r.origin_coords){mapBounds.push(r.origin_coords);const width=mapLineWidth(gr.length);const line=L.polyline([r.origin_coords,r.destination_coords],{pane:'flows',color:colors[r.corpus],weight:width,opacity:.65,dashArray:gr.every(x=>x.origin_basis.startsWith('Assumed'))?'6 5':null,bubblingMouseEvents:false}).addTo(layer).bindTooltip(esc(r.corpus+': '+r.origin+' → '+r.destination_label+' ('+gr.length+' records)'));line.on('click',()=>{showRecords(gr.map(x=>x.record_id));highlight(k)});mapLines.push({line,id:k,width,count:gr.length,origin:r.origin_id,corpus:r.corpus});if(!origins.has(r.origin_id))origins.set(r.origin_id,[]);origins.get(r.origin_id).push(...gr);}
 });
 origins.forEach((gr,id)=>{if(Object.values(municipalNodes).some(n=>n.id===id)||points.has(id))return;const r=gr[0],cs=[...new Set(gr.map(r=>r.corpus))];const marker=L.circleMarker(r.origin_coords,{pane:'places',radius:6,color:cs.length===1?colors[cs[0]]:'#40503d',weight:3,fillColor:'#fff',fillOpacity:1,bubblingMouseEvents:false}).addTo(layer).bindTooltip(esc(r.origin)+' — recorded origin');marker.on('click',()=>showRecords(gr.map(r=>r.record_id)));mapMarkers.push({marker,id,corpora:cs});});
 points.forEach((gr,id)=>{const cs=[...new Set(gr.map(r=>r.corpus))],r=gr[0];const marker=L.circleMarker(r.destination_coords,{pane:'places',radius:4+2*Math.sqrt(gr.length),color:'#222',weight:1.5,fillColor:cs.length===1?colors[cs[0]]:'#40503d',fillOpacity:.9,bubblingMouseEvents:false}).addTo(layer).bindTooltip(esc(r.destination_label),{permanent:false}).bindPopup('<b>'+esc(r.destination_label)+'</b><br>'+gr.length+' death records<br>'+esc(cs.join(', ')));marker.on('click',()=>{highlight(id);showRecords(gr.map(x=>x.record_id))});mapMarkers.push({marker,id,corpora:cs});});
 Object.entries(municipalNodes).forEach(([corpus,n])=>{mapBounds.push(n.coords);const marker=L.marker(n.coords,{pane:'origins',icon:L.divIcon({className:'municipality-icon',html:'<span style="background:'+colors[corpus]+'"></span>',iconSize:[18,18],iconAnchor:[9,9]}),zIndexOffset:1000,bubblingMouseEvents:false}).addTo(layer).bindTooltip(esc(municipalNames[corpus])+' — collection centre',{permanent:false});marker.on('click',()=>{highlight(null,corpus);showRecords(rs.filter(r=>r.corpus===corpus).map(r=>r.record_id))});mapMarkers.push({marker,id:n.id,corpora:[corpus],municipal:true});});
 $('coverage').textContent=rs.length+' eligible death records; '+mapped+' with mapped destinations; '+(rs.length-mapped)+' unlocated or uncertain. Regional totals include both mapped and unmapped records. Region choices above show only regions with mapped results under the current filters. Transylvanian workplace/residence records are not included in this death map.';
 const counts={};rs.forEach(r=>{const key=regionEnglish(r.region_group);counts[key]??={};counts[key][r.corpus]=(counts[key][r.corpus]||0)+1});
 $('regions').innerHTML='<table><tr><th>Recorded region</th><th>Pontebba</th><th>Dogna</th><th>Moggio Udinese</th><th>Total</th></tr>'+Object.entries(counts).sort((a,b)=>Object.values(b[1]).reduce((s,v)=>s+v,0)-Object.values(a[1]).reduce((s,v)=>s+v,0)).map(([k,c])=>'<tr><td>'+esc(k)+'</td>'+['Pontebba','Dogna','Moggio'].map(s=>'<td>'+(c[s]||0)+'</td>').join('')+'<td>'+Object.values(c).reduce((s,v)=>s+v,0)+'</td></tr>').join('')+'</table><details class="unmapped"><summary><strong>Unmapped evidence</strong></summary><p>These records have no reliable destination coordinates or contain an uncertain place identification. They remain in the totals but are not drawn as points on the map.</p><p>Click a reference below to open its original fields in “Records supporting your selection”, then check the place name, notes and source reference.</p>'+rs.filter(r=>!r.destination_coords).map(r=>'<button data-record="'+r.record_id+'">'+esc(r.record_id+': '+r.destination)+'</button> ').join('')+'</details>';
 $('regions').querySelectorAll('[data-record]').forEach(b=>b.onclick=()=>showRecords([b.dataset.record]));
};
const drawMapWithSourceCoordinates=drawMap;
drawMap=function(){drawMapWithSourceCoordinates();
 if($('map-source').value!=='all')highlight(null,$('map-source').value);
 $('regions').querySelectorAll('[data-record]').forEach(button=>{const r=recordIndex[button.dataset.record];if(r?.mapping_reason){button.title=r.mapping_reason;const reason=document.createElement('span');reason.className='small';reason.textContent=' — '+r.mapping_reason;button.after(reason);}});
 mapMarkers.filter(m=>!m.municipal).forEach(m=>{const rs=filtered.filter(r=>r.destination_id===m.id);if(rs.some(r=>r.death_place_uncertain||['approximate','probable'].includes(r.destination_geocoding?.status))){m.marker.setStyle({color:'#a46b00',dashArray:'3 3',weight:2.5});m.marker.bindTooltip(esc(rs[0].destination_label)+' — geographic review available; see supporting records');}});
 $('coverage').innerHTML+=' <a href="v3/geocoding-review.csv" download>Download locality identifications and sources (CSV)</a> · <a href="v3/geocoding-review.json" download>JSON</a>. Points represent localities, not exact death addresses. Ochre dashed outlines mark source flags, probable identifications or approximate historical locations.';
};
drawGraph=function(){
 const mode=$('mode').value,shared=$('shared').checked,min=Math.max(1,Number($('weight').value)||1),ns=new Map(),es=new Map(),sources=new Map();
 const eligible=filtered.filter(r=>r.destination_usable&&(mode==='surname'?r.surname_key:r.origin&&!/^(not recorded|unknown|not applicable|\?)$/i.test(r.origin.trim())));
 const placeLabel=id=>V3.nodes.find(n=>n.id===id)?.label;
 const endpoints=r=>mode==='surname'?['surname:'+r.surname_key,'dest:'+r.destination_id]:['place:'+r.origin_id,'place:'+r.destination_id];
 eligible.forEach(r=>{for(const key of mode==='surname'?[r.surname_key]:endpoints(r)){if(!sources.has(key))sources.set(key,new Set());sources.get(key).add(r.corpus)}});
 eligible.forEach(r=>{const [a,b]=endpoints(r);if(shared&&(mode==='surname'?(sources.get(r.surname_key)?.size||0)<2:!([a,b].some(id=>(sources.get(id)?.size||0)>1))))return;
  if(!ns.has(a))ns.set(a,{id:a,label:mode==='destination'?(placeLabel(r.origin_id)||r.origin):r.surname,color:'#8DB9F4',value:0,shape:'dot'});
  if(!ns.has(b))ns.set(b,{id:b,label:r.destination_label,color:'#D65F5F',value:0,shape:'dot'});
  const key=[a,b,r.destination_type,r.corpus].join('|');if(!es.has(key))es.set(key,{from:a,to:b,kind:r.destination_type,corpus:r.corpus,refs:[],color:colors[r.corpus]});es.get(key).refs.push(r.record_id);
 });
 activeEdges=[...es.values()].filter(e=>e.refs.length>=min).map((e,i)=>({...e,id:i,width:1+Math.log2(e.refs.length),title:esc(ns.get(e.from).label+' → '+ns.get(e.to).label+' | '+e.kind+' | '+e.corpus+' | '+e.refs.length+' records'+(e.from===e.to?' | Same-place attestation, not a movement':'')),dashes:e.kind.startsWith('Recorded'),arrows:mode==='destination'?{to:{enabled:true,scaleFactor:.6}}:{to:{enabled:false}}}));
 const ids=new Set(activeEdges.flatMap(e=>[e.from,e.to]));activeNodes=[...ns.values()].filter(n=>ids.has(n.id));activeEdges.forEach(e=>{ns.get(e.from).value+=e.refs.length;ns.get(e.to).value+=e.refs.length});
 activeEdges.forEach(e=>{if(e.kind.startsWith('Child locality'))e.dashes=[2,6];});
 // Stable radial clusters; no ongoing physics and no long vertical columns.
 const outgoing=new Set(activeEdges.map(e=>e.from)),incoming=new Set(activeEdges.map(e=>e.to));
 const left=activeNodes.filter(n=>mode==='destination'?outgoing.has(n.id):!n.id.startsWith('dest:')).sort((a,b)=>b.value-a.value||a.label.localeCompare(b.label));
 const right=activeNodes.filter(n=>mode==='destination'?!outgoing.has(n.id):n.id.startsWith('dest:')).sort((a,b)=>a.label.localeCompare(b.label));
 const ring=(nodes,cx,cy,inner=200)=>{let offset=0,radius=inner;while(offset<nodes.length){const count=Math.min(nodes.length-offset,Math.max(8,Math.floor(2*Math.PI*radius/100)));for(let i=0;i<count;i++){const angle=2*Math.PI*i/count-Math.PI/2;const n=nodes[offset+i];n.x=cx+radius*Math.cos(angle);n.y=cy+radius*Math.sin(angle);}offset+=count;radius+=170;}};
 if(mode==='destination'){
  left.forEach((n,i)=>{const angle=i*2.399963229728653,d=left.length===1?0:250*Math.sqrt(i);n.x=d*Math.cos(angle);n.y=d*Math.sin(angle);const corpus=Object.entries(municipalNames).find(([c,name])=>name===n.label)?.[0];n.color=incoming.has(n.id)?'#7A5195':corpus?colors[corpus]:'#8DB9F4';n.font={size:n.value>=15?24:18,strokeWidth:5,strokeColor:'#fff'};});
  const leaves=new Map(left.map(n=>[n.id,[]]));right.forEach(n=>{const links=activeEdges.filter(e=>e.to===n.id).sort((a,b)=>b.refs.length-a.refs.length);if(links[0])leaves.get(links[0].from).push(n);});left.forEach(n=>ring(leaves.get(n.id),n.x,n.y,220));
  activeNodes.forEach(n=>{const count=sources.get(n.id)?.size||0;n.borderWidth=count>1?3:1;n.title=esc(n.label+' | '+count+' source collections');});
 }else{
  const neighbours=new Map(left.map(n=>[n.id,[]]));right.forEach(n=>{const edges=activeEdges.filter(e=>e.to===n.id).sort((a,b)=>b.refs.length-a.refs.length);if(edges[0])neighbours.get(edges[0].from).push(n);});
  const ranked=[...left].sort((a,b)=>b.value-a.value||a.label.localeCompare(b.label));const radius=Math.max(700,Math.sqrt(activeNodes.length)*80);
  ranked.forEach((n,i)=>{const angle=i*2.399963229728653,d=radius*Math.sqrt((i+.5)/ranked.length);n.x=d*Math.cos(angle);n.y=d*Math.sin(angle);ring(neighbours.get(n.id)||[],n.x,n.y,100);});
 }
 const options={nodes:{font:{size:18,strokeWidth:5,strokeColor:'#fff'},scaling:{min:6,max:26},borderWidth:1},edges:{smooth:{type:'continuous'},color:{inherit:false,opacity:.35},selectionWidth:3},physics:{enabled:false},interaction:{hover:true,navigationButtons:true,hideEdgesOnDrag:true},layout:{improvedLayout:false}};
 if(!graph){graph=new vis.Network($('graph'),{nodes:[],edges:[]},options);graph.on('click',p=>{const rs=p.edges.length?activeEdges.filter(e=>p.edges.includes(e.id)).flatMap(e=>e.refs):activeEdges.filter(e=>p.nodes.includes(e.from)||p.nodes.includes(e.to)).flatMap(e=>e.refs);if(rs.length)showRecords(rs);else $('detail').hidden=true;});}
 graph.setOptions(options);graph.setData({nodes:activeNodes,edges:activeEdges});
 if(mode==='destination'){graph.setOptions({physics:{enabled:true,solver:'forceAtlas2Based',forceAtlas2Based:{gravitationalConstant:-100,centralGravity:.01,springLength:180,avoidOverlap:1},stabilization:{iterations:220,fit:true}}});graph.once('stabilizationIterationsDone',()=>{graph.stopSimulation();graph.setOptions({physics:{enabled:false}});graph.fit();});graph.once('stabilized',()=>graph.setOptions({physics:{enabled:false}}));graph.stabilize(220);}else graph.fit();
 $('network-note').textContent=mode==='surname'?'Surnames and destinations form radial clusters. Shared surnames do not establish kinship. Zoom for labels or filter to explore a smaller network.':'Each node is a place. Arrows connect origin → death place or recorded workplace/residence. A place shared by different sources is one node, including when it is both origin and destination. Sources colour the links; they are not nodes. These attestations indicate plausible mobility, not complete individual itineraries. Same-place loops are not movements.';
 $('graph-legend').innerHTML=(mode==='surname'?swatch('#8DB9F4','Surname'):swatch('#8DB9F4','Origin')+Object.entries(municipalNames).map(([c,name])=>swatch(colors[c],name+' (origin)')).join('')+swatch('#7A5195','Both origin and destination'))+swatch('#D65F5F','Destination')+'<div class="legend-lines">'+Object.entries(colors).map(([c,color])=>'<span style="border-color:'+color+'">'+esc(c)+' links</span>').join('')+'</div><p>Solid line: recorded death place. Dashed line: recorded workplace/residence (Transylvanian sources). Line width and node size reflect record counts. Thick node borders indicate multiple source collections. Click a node or line for its supporting records.</p>';
 $('metrics').textContent=activeNodes.length+' nodes; '+activeEdges.length+' source/type-specific links; '+activeEdges.reduce((s,e)=>s+e.refs.length,0)+' record–relation attestations.';
};
$('map-source').onchange=()=>{$('source').value='all';$('column-value').value='';columns();update();};
const priorSourceChange=$('source').onchange;$('source').onchange=()=>{$('map-source').value='all';priorSourceChange();};
$('fit').onclick=()=>{if(mapBounds.length)map.fitBounds(mapBounds,{padding:[35,35]});};
const priorReset=$('reset').onclick;$('reset').onclick=()=>{$('map-source').value='all';priorReset();};
function renderUsageAudit(){
 const selected=new Set(filtered.map(r=>r.record_id)),used=new Set(activeEdges.flatMap(e=>e.refs));
 const records=V3.records.map(r=>{
  let status='Included',reason='';const a=V3.usage_audit.find(x=>x.record_id===r.record_id);
  if(!selected.has(r.record_id)){status='Filtered out';reason='Current source, search, certainty, age, occupation, region or column filter';}
  else if(view==='map'){
   if(r.corpus==='Transylvania'&&!$('context-layer').checked){status='Outside active map layer';reason='Non-death evidence. Enable the Transylvanian workplace / residence layer; this is not a missing-coordinate classification.';}
   else if(r.corpus==='Transylvania'&&a.context_map_point==='Included'){status=r.origin_coords?'Included':'Point only';reason='Optional non-death evidence; municipality reference, not an exact industrial site. '+(r.origin_coords?'Origin association shown.':'No accepted origin coordinates.');}
   else if(a.map_point!=='Included'){status='Not representable in this view';reason=r.corpus==='Transylvania'?a.context_map_reason:a.map_point_reason;}
   else if(!mapEligible(r)){status='Filtered out';reason=$('map-source').value!=='all'&&r.corpus!==$('map-source').value?'Municipal collection filter':'Deaths recorded in Italy are excluded by the current checkbox';}
   else if(a.map_line!=='Included'){status='Point only';reason=a.map_line_reason;}
   else reason='Destination point and origin–destination line';
  }else if(view==='network'){
   const field=$('mode').value==='surname'?'surname_network':'place_network';
   if(a[field]!=='Included'){status='Not representable in this view';reason=a[field+'_reason'];}
   else if(!used.has(r.record_id)){status='Filtered out';reason='Shared-place/surname filter and/or minimum edge-weight threshold';}
   else reason=r.destination_type;
  }else reason='All original fields retained in the source table and download';
  return {record_id:r.record_id,source:r.corpus,status,reason};
 });
 const counts={};records.forEach(r=>counts[r.status]=(counts[r.status]||0)+1);
 $('data-usage').innerHTML='<details><summary><strong>Data coverage and exclusions</strong></summary><p>All '+V3.records.length+' records remain in the archive. This panel accounts for every record in the current view, including filters. “Point only” means that a death place is shown but its origin cannot be mapped.</p><p>'+Object.entries(counts).map(([k,v])=>esc(k)+': '+v).join(' · ')+'</p><p><a href="v3/data-usage-audit.csv" download>Download full eligibility audit (CSV, before filters)</a> · <button id="usage-export">Download current-view audit (JSON)</button></p><p>Transcribed relatives, notes, residence fields and other source details remain searchable even when they are not used to draw an edge. A child locality is linked to family origin as an association, not evidence that the infant personally migrated; these graph links are dotted.</p><label>Find a record <input id="usage-search" placeholder="Record ID, source or exclusion reason"></label><div id="usage-rows"></div></details>';
 const draw=()=>{const q=$('usage-search').value.toLowerCase(),rs=records.filter(r=>Object.values(r).join(' ').toLowerCase().includes(q));$('usage-rows').innerHTML='<p>'+rs.length+' matching records (showing the first 50; narrow the search or download the full audit).</p><div class="scroll"><table><tr><th>Record</th><th>Source</th><th>Status</th><th>Reason / use</th></tr>'+rs.slice(0,50).map(r=>'<tr><td>'+esc(r.record_id)+'</td><td>'+esc(r.source)+'</td><td>'+esc(r.status)+'</td><td>'+esc(r.reason)+'</td></tr>').join('')+'</table></div>';};
 $('usage-search').oninput=draw;draw();$('usage-export').onclick=()=>{const url=URL.createObjectURL(new Blob([JSON.stringify(records,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='inwood-current-view-audit.json';a.click();URL.revokeObjectURL(url);};
}
const updateWithAudit=update;update=function(){updateWithAudit();renderUsageAudit();};
update();
