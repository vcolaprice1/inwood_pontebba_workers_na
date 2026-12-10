// Fixed frequency legend for the death-destination map only.
const drawMapBeforeWeights=drawMap;
drawMap=function(){drawMapBeforeWeights();$('coverage').innerHTML+='<p><strong>Line weights:</strong> record counts per collection and origin–destination pair; fixed logarithmic scale, 2.7–7.5 pixels. The scale does not change when choosing one or all municipalities. Selection changes opacity, not the statistical width. Counts are available in tooltips.</p>';};
const initializeMapBeforeWeights=initMap;
initMap=function(){const existed=Boolean(map);initializeMapBeforeWeights();if(existed)return;const legend=L.control({position:'bottomleft'});legend.onAdd=()=>{const el=L.DomUtil.create('div','map-legend');el.innerHTML='<strong>Line frequency</strong>'+[1,2,5,10,20].map(n=>'<div><span style="display:inline-block;width:35px;border-top:'+mapLineWidth(n)+'px solid #40503d;vertical-align:middle;margin:7px"></span>'+n+(n===20?'+':'')+' records</div>').join('')+'<small>Widths stay fixed on selection.</small>';L.DomEvent.disableClickPropagation(el);return el;};legend.addTo(map);};
update();
