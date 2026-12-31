import json,re
md=open('../data/ratings.md').read()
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
# Nothing goes live with a wrong or unproven platform, year or season count (check/README.md)
import sys; sys.path.append('../check'); import facts
_bad=facts.run()
if _bad: raise SystemExit("Fact check failed, so index.html was not built:\n"+"\n".join(f"  {b[0]}: {b[1]} | {b[2]}: {b[4]}" for b in _bad)+"\nSee check/README.md: python3 check/facts.py --todo lists the lookups.")
# Alvin wants every scored pick on the site, not only the top 50
for k,v in json.load(open('../data/all_ranked.json')).items(): data[k]=v
for k in ['switch','ios','other','movies','tv','board','bga']:
    for p in data[k]:
        if p['t'] in bgg.BGG:
            p['bgg'],p['hon']=bgg.BGG[p['t']][0],bgg.BGG[p['t']][1]
        elif wiki.WIKI.get(p['t']): p['wiki']=wiki.WIKI[p['t']]
for p in data['travel']:
    p['wiki']=wiki.WIKI_TRAVEL[p['t']]; p['line'],p['eat']=travel_extra.EXTRA[p['t']]
# pictures (built by scripts/images.py): only what each shown pick needs
im=json.load(open('../data/images.json'))
nopic=[]
import hashlib,urllib.parse
def commons_path(f):   # where Wikimedia keeps a file: a/ab/Name.jpg
    f=f.replace(' ','_');f=f[0].upper()+f[1:];h=hashlib.md5(f.encode()).hexdigest();return f'{h[0]}/{h[:2]}/{urllib.parse.quote(f)}'
for k in ['switch','ios','other','movies','tv','board','bga','travel']:
    for p in data[k]:
        t=p['t']; x={}
        if k in('board','bga'): x={'b':im['bgg'].get(str(p.get('bgg')))}
        elif k=='travel': x={'c':im['travel'].get(t),'f':im['food'].get(t)}
        elif k=='tv': x={'m':im['tv'].get(t)}
        elif k=='movies': x={'a':im['anime'].get(t)}
        else: x={'s':im['steam'].get(t)} if t in im['steam'] else {'i':im['ios'].get(t)}
        x={a:b for a,b in x.items() if b}
        # small covers for the cards: v = Steam's portrait cover, t = TV poster, h = first travel photo
        if 's' in x: x['v']=f"{x['s'][0]}/{im['steam_cover'].get(str(x['s'][0]),'library_600x900.jpg')}"
        if 'm' in x and str(x['m']) in im['tv_poster']: x['t']=im['tv_poster'][str(x['m'])]
        if 'c' in x: x['h']=commons_path(x['c'][0][0])
        if x: p['px']=x
        elif k!='movies': nopic.append(t)
print('only Wikipedia pictures or none:',nopic)
miss=[p['t'] for k in ['switch','ios','other','movies','tv'] for p in data[k] if 'wiki' not in p]
print('no wiki page:',miss)
# running times for the length filter (minutes, from Wikipedia)
_len=json.load(open('../data/lengths.json'))
for p in data['movies']:
    if p['t'] in _len: p['len']=_len[p['t']]
print('no running time, so the length filter skips them:',[p['t'] for p in data['movies'] if 'len' not in p])
# where the main button in the popup goes: exact App Store, Steam and Board Game Arena pages (other sites get a search)
_ev=json.load(open('../check/evidence.json'))['games'];_ar=json.load(open('../data/bga_names.json'));_no=[]
_nz=lambda x:re.sub('[^a-z0-9]','',x.lower())
for p in data['ios']:
    a=(_ev.get(p['t']) or {}).get('app') or []; a=sorted(a,key=lambda r:_nz(r[1])!=_nz(p['t']))
    if a: p['app']=a[0][0]
    else: _no.append(p['t'])
for p in data['other']:
    a=(_ev.get(p['t']) or {}).get('steam')
    if a: p['steam']=a[0]
for p in data['switch']:
    if p['tag'].startswith('Switch Online'): p['nso']=1   # part of the membership, not sold by itself, so no store button
for p in data['bga']:
    if p['t'] in _ar: p['arena']=_ar[p['t']]
    else: _no.append(p['t'])
import streaming; streaming.attach(data)      # where it streams, looked up by streaming.py
html=html.replace('/*SERVICES*/null',json.dumps(streaming.MAIN))
import prices; prices.attach(data)      # US prices, looked up by prices.py
print('no direct store or BGA page (add to check/evidence.json or data/bga_names.json):',_no)
# genre chips, what changed since the last update, and the closest picks to each title he rated
import genres,extras,predlog
chips={}
for k in extras.LISTS:
    for p in data[k]:
        p['g']=genres.of(k,p); assert p['g'], f"no genre for {k} | {p['t']}: add it to genres.py"
    chips[k]=genres.chips(k,data[k])
_rk=dict(switch='games',ios='games',other='games',board='board',bga='board',movies='movies',tv='tv')
_rated={k:{predlog.nz(t) for t in (_r[_rk[k]] if k in _rk else [c for cs in tiers.values() for c in cs])} for k in extras.LISTS}
ch=extras.changes(data,_rated)
print('since',ch['since'],{k:(len(v['new']),len(v['moved']),len(v['gone'])) for k,v in ch.items() if k!='since'})
html=html.replace('/*CHIPS*/null',json.dumps(chips)).replace('/*CHANGES*/null',json.dumps(ch,ensure_ascii=False)).replace('/*LIKE*/null',json.dumps(extras.like(data,_r,tiers),ensure_ascii=False))
html=html.replace('/*DATA*/null',json.dumps(data,ensure_ascii=False).replace('</','<\\/'))
html=html.replace('/*RATINGS*/null',open('../data/ratings.json').read().replace('</','<\\/'))
html=html.replace('/*WORLD*/null',open('world.json').read())
html=html.replace('/*TIERS*/null',json.dumps(tiers,ensure_ascii=False))
html=html.replace('/*DATES*/null',json.dumps(ratings.dates(),ensure_ascii=False).replace('</','<\\/'))
html=html.replace('/*IDS*/null',json.dumps(ratings.elsewhere(),ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
import swept; html=html.replace('/*SWEPT*/{j:[],r:[]}',json.dumps(swept.compact(list(_r['games'])),ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
import datetime,zoneinfo; _d=datetime.datetime.now(zoneinfo.ZoneInfo('America/Los_Angeles')); html=html.replace('/*BUILT*/',f'{_d:%b} {_d.day}, {_d.year}')      # the date in the header: the day the page was last updated
html=html.replace('/*REPORT*/null',open('../data/model_report.json').read())
open('../index.html','w').write(html)
print(len(html), sum(len(v) for v in tiers.values()))
