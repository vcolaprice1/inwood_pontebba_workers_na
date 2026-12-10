// Supplementary geography stays distinct from the death-register layer and graph IDs.
function contextEligible(r){return $('context-layer').checked&&r.corpus==='Transylvania'&&(r.map_events?.length||(r.destination_usable&&r.destination_coords));}
const drawDeathMap=drawMap;
drawMap=function(){
 drawDeathMap();
 const rows=filtered.filter(contextEligible),points=new Map(),edges=new Map();
 const coordKey=coords=>coords.map(n=>Number(n).toFixed(5)).join(',');
 rows.forEach(r=>{
  const events=r.map_events||[{label:r.map_label||r.destination_label,coords:r.destination_coords,kind:r.destination_type}];
  events.forEach(event=>{
   const id='context:'+coordKey(event.coords),title=event.label;
   if(!points.has(id))points.set(id,{coords:event.coords,title,records:new Set(),events:[]});
   const p=points.get(id);p.records.add(r.record_id);p.events.push(event);
   if(r.origin_coords){const key=[r.origin_id,id,r.destination_type].join('|');if(!edges.has(key))edges.set(key,{id,coords:event.coords,title,origin:r.origin_coords,originId:r.origin_id,originLabel:r.origin,kind:r.destination_type,records:new Set()});edges.get(key).records.add(r.record_id);}
  });
 });
 edges.forEach(e=>{
  const count=e.records.size,width=mapLineWidth(count),child=e.kind.startsWith('Child');
  const line=L.polyline([e.origin,e.coords],{pane:'flows',color:colors.Transylvania,weight:width,opacity:.65,dashArray:child?'2 6':'9 5',bubblingMouseEvents:false}).addTo(layer).bindTooltip(esc(e.originLabel+' → '+e.title+' ('+count+' records; '+(child?'family-origin association, not infant migration':'workplace/residence, not death')+')'));
  line.on('click',()=>{highlight(e.id);showRecords([...e.records]);});mapLines.push({line,id:e.id,width,count,origin:e.originId,corpus:'Transylvania'});
  if(!mapBounds.some(c=>coordKey(c)===coordKey(e.origin))){const marker=L.circleMarker(e.origin,{pane:'places',radius:6,color:colors.Transylvania,weight:3,fillColor:'#fff',fillOpacity:1,bubblingMouseEvents:false}).addTo(layer).bindTooltip(esc(e.originLabel)+' — recorded origin');marker.on('click',()=>showRecords([...e.records]));mapMarkers.push({marker,id:e.originId,corpora:['Transylvania']});mapBounds.push(e.origin);}
 });
 points.forEach((p,id)=>{
  const marker=L.marker(p.coords,{pane:'places',icon:L.divIcon({className:'context-place',html:'<span></span>',iconSize:[18,18],iconAnchor:[9,9]}),bubblingMouseEvents:false}).addTo(layer).bindTooltip(esc(p.title)+' — non-death evidence; municipal reference').bindPopup('<b>'+esc(p.title)+'</b><br>'+p.records.size+' records of workplace/residence or child-locality associations.<br>Reference point only: factory, mountain, colony and house sites are not precisely located.');
  marker.on('click',()=>{highlight(id);showRecords([...p.records]);});mapMarkers.push({marker,id,corpora:['Transylvania'],symbol:true});mapBounds.push(p.coords);
 });
 if($('map-source').value!=='all')highlight(null,$('map-source').value);
 const unique=rows.length,attestations=rows.reduce((n,r)=>n+(r.map_events?.length||1),0);
 $('coverage').innerHTML=$('coverage').innerHTML.replace('Transylvanian workplace/residence records are not included in this death map.','Death totals do not include the separate Transylvanian evidence layer.');
 $('coverage').innerHTML+='<p><strong>Optional Transylvanian evidence:</strong> '+($('context-layer').checked?unique+' records / '+attestations+' place attestations shown.':'Layer disabled; these records are not classified as missing coordinates.')+' Green diamonds and dashed green lines are workplaces/residences or child-locality associations, never deaths. Municipal reference points can aggregate distinct outlying sites; click for the original place strings. One dated record has two separate points (1912 and 1914); no journey between them is inferred.</p><p><strong>Line weights:</strong> record counts per collection and origin–destination pair; fixed logarithmic scale, 2.7–7.5 pixels. The scale does not change when choosing one or all municipalities. Selection changes opacity, not the statistical width. Counts are available in tooltips.</p>';
 $('stats').textContent=filtered.filter(mapEligible).length+' eligible death records'+($('context-layer').checked?' + '+unique+' mapped non-death records':'')+' / '+V3.records.length+' archival rows';
};
const initializeMapBeforeContext=initMap;
initMap=function(){const existed=Boolean(map);initializeMapBeforeContext();if(existed)return;const legend=L.control({position:'bottomleft'});legend.onAdd=()=>{const el=L.DomUtil.create('div','map-legend');el.innerHTML='<strong>Frequency / contextual evidence</strong>'+[1,2,5,10,20].map(n=>'<div><span style="display:inline-block;width:35px;border-top:'+mapLineWidth(n)+'px solid #40503d;vertical-align:middle;margin:7px"></span>'+n+(n===20?'+':'')+' records</div>').join('')+'<div><span class="context-key">◆</span> Transylvanian evidence (optional, not deaths)</div><small>Diamond: municipality reference.<br>Dashed green line: workplace/residence.<br>Dotted green line: child-family association.<br>Widths stay fixed on selection.</small>';L.DomEvent.disableClickPropagation(el);return el;};legend.addTo(map);};
$('context-layer').onchange=update;
const resetBeforeContext=$('reset').onclick;$('reset').onclick=()=>{$('context-layer').checked=false;resetBeforeContext();};
update();
