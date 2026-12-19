const topo=require('./node_modules/world-atlas/land-110m.json');
const {feature}=require('topojson-client');
const land=feature(topo,topo.objects.land);
// equirectangular, width 1000 x 500, crop lat 84..-58
const W=1000,H=430,top=84,bot=-58;
const px=(lon,lat)=>[((lon+180)/360*W).toFixed(1),((top-lat)/(top-bot)*H).toFixed(1)];
let d='';
for(const f of land.features){const g=f.geometry;const polys=g.type==='Polygon'?[g.coordinates]:g.coordinates;
 for(const p of polys)for(const ring of p){ if(ring.length<4)continue; d+='M'+ring.map(c=>px(c[0],c[1]).join(',')).join('L')+'Z';}}
require('fs').writeFileSync('land.txt',d);console.log(d.length);
