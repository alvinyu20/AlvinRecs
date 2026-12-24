// Builds world.json (country shapes and names for the map) from Natural Earth, which is public domain.
// Only needed again to change the detail: npm i world-atlas topojson-client topojson-simplify polylabel && node mkworld.js world.json
const T=require('topojson-client'),S=require('topojson-simplify'),pl=require('polylabel');const polylabel=pl.default||pl;
const MIN=+(process.argv[3]||.012),K=25; // smallest detail kept, and steps per map unit
let t=require('world-atlas/countries-50m.json');t.objects.countries.geometries=t.objects.countries.geometries.filter(g=>g.properties.name!=='Antarctica');
// Mercator, 1000 wide
const M=([lon,lat])=>[(lon+180)/360*1000,500-Math.log(Math.tan(Math.PI/4+Math.max(-84,Math.min(84,lat))*Math.PI/360))/Math.PI*500];
let arcs=t.arcs.map(a=>{let x=0,y=0;return a.map(p=>{x+=p[0];y+=p[1];return M([x*t.transform.scale[0]+t.transform.translate[0],y*t.transform.scale[1]+t.transform.translate[1]])})});
let P={type:'Topology',objects:t.objects,arcs};P=S.simplify(S.presimplify(P),MIN);P=S.filter(P,S.filterAttachedWeight(P,.02));
const used=new Map(),out=[];const id=i=>{const j=i<0?~i:i;if(!used.has(j)){used.set(j,out.length);let px=0,py=0;const o=[];P.arcs[j].forEach((p,n)=>{const x=Math.round(p[0]*K),y=Math.round(p[1]*K);if(n&&x===px&&y===py)return;o.push(x-px,y-py);px=x;py=y});out.push(o.join(' '))}const n=used.get(j);return i<0?~n:n};
const NAME={'United States of America':'United States','Dem. Rep. Congo':'DR Congo','Bosnia and Herz.':'Bosnia','Central African Rep.':'Central African Republic','Dominican Rep.':'Dominican Republic','W. Sahara':'Western Sahara','S. Sudan':'South Sudan','Eq. Guinea':'Equatorial Guinea','Macedonia':'North Macedonia','eSwatini':'Eswatini'};
const C=P.objects.countries.geometries.filter(g=>g.arcs&&g.type).map(g=>{const polys=g.type==='Polygon'?[g.arcs]:g.arcs;let best=null;
 for(const p of T.feature(P,g).geometry.type==='Polygon'?[T.feature(P,g).geometry.coordinates]:T.feature(P,g).geometry.coordinates){const c=polylabel(p,.05);if(!best||c.distance>best.distance)best=c}
 return [NAME[g.properties.name]||g.properties.name,+best[0].toFixed(1),+best[1].toFixed(1),+best.distance.toFixed(1),polys.map(p=>p.map(r=>r.map(id)))]});
const s=JSON.stringify({k:K,a:out,c:C});require('fs').writeFileSync(process.argv[2],s);console.log(C.length,'countries',out.length,'arcs',s.length,'bytes, gzipped',require('zlib').gzipSync(s).length);
