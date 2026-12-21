import json,re
md=open('../data/ratings.md').read()
taste=re.search(r"## TASTE.*?\n(.*?)\n\n",md,re.S).group(1).strip()
import ratings
_r, tiers = ratings.load()
if not tiers:
    tiers={}
    for t in "SABCDF":
        m=re.search(rf"^{t}: (.*)$",md.split("## TRAVEL")[1],re.M)
        tiers[t]=[x.strip() for x in m.group(1).split(",")]
html=open('template.html').read()
import wiki,bgg,travel_extra
data=json.load(open('../data/recs.json'))
for k in ['switch','ios','other','movies','tv','board','bga']:
    for p in data[k]:
        if p['t'] in bgg.BGG:
            p['bgg'],p['hon']=bgg.BGG[p['t']][0],bgg.BGG[p['t']][1]
        elif wiki.WIKI.get(p['t']): p['wiki']=wiki.WIKI[p['t']]
for p in data['travel']:
    p['wiki']=wiki.WIKI_TRAVEL[p['t']]; p['line'],p['eat']=travel_extra.EXTRA[p['t']]
miss=[p['t'] for k in ['switch','ios','other','movies','tv'] for p in data[k] if 'wiki' not in p]
print('no wiki page:',miss)
html=html.replace('/*DATA*/null',json.dumps(data,ensure_ascii=False).replace('</','<\\/'))
html=html.replace('/*RATINGS*/null',open('../data/ratings.json').read().replace('</','<\\/'))
html=html.replace('/*LAND*/',open('land.txt').read())
html=html.replace('/*TIERS*/null',json.dumps(tiers,ensure_ascii=False))
html=html.replace('/*TASTE*/""',json.dumps(taste,ensure_ascii=False))
open('../index.html','w').write(html)
print(len(html), sum(len(v) for v in tiers.values()))
