import json,re
md=open('../data/ratings.md').read()
taste=re.search(r"## TASTE.*?\n(.*?)\n\n",md,re.S).group(1).strip()
tiers={}
for t in "SABCDF":
    m=re.search(rf"^{t}: (.*)$",md.split("## TRAVEL")[1],re.M)
    tiers[t]=[x.strip() for x in m.group(1).split(",")]
html=open('template.html').read()
html=html.replace('/*DATA*/null',open('../data/recs.json').read().replace('</','<\\/'))
html=html.replace('/*RATINGS*/null',open('../data/ratings.json').read().replace('</','<\\/'))
html=html.replace('/*LAND*/',open('land.txt').read())
html=html.replace('/*TIERS*/null',json.dumps(tiers,ensure_ascii=False))
html=html.replace('/*TASTE*/""',json.dumps(taste,ensure_ascii=False))
open('../index.html','w').write(html)
print(len(html), sum(len(v) for v in tiers.values()))
