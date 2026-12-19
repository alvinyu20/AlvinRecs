import itertools, statistics as st
keys=["food","culture","untouched","pretty","activities","nature","arch","history"]
T={"S":9.5,"A":8.5,"B":7.5,"C":6.5,"D":5.5,"F":4}
CAL=[("Tokyo","S",(10,9,4,8,10,5,8,7)),("Singapore","S",(10,7,3,9,8,6,8,6)),("Bagan","S",(6,10,7,10,7,8,10,4)),
("Guilin","S",(7,7,6,10,8,10,5,3)),("Barcelona","S",(9,8,3,9,8,6,10,6)),("Taipei","A",(10,8,6,6,8,6,5,7)),
("Kyoto","A",(8,10,3,10,7,7,10,5)),("Mexico City","A",(9,9,5,7,9,4,8,8)),("Budapest","A",(6,7,5,9,8,4,9,9)),
("Hanoi","A",(9,8,5,7,7,5,6,8)),("Jeonju","A",(10,8,8,7,5,4,7,4)),
("Chiang Mai","B",(8,7,4,6,8,7,6,3)),("Seoul","B",(8,7,5,6,8,5,6,7)),("London","B",(6,8,2,7,9,4,8,8)),
("Paris","C",(6,8,1,9,8,3,9,8)),("Rome","C",(5,9,1,8,7,3,10,6)),("Luang Prabang","C",(6,8,5,8,5,7,7,3)),
("Phnom Penh","D",(5,6,5,4,5,3,4,8)),("Naples","D",(5,6,3,5,5,5,6,4)),("Stockholm","D",(4,6,4,8,5,5,7,5)),
("Cairo","D",(5,8,4,3,6,3,8,5)),("Pattaya","F",(5,2,2,3,4,4,2,1)),("Vatican City","F",(2,6,1,7,3,1,9,4))]
def rank(v):
    s=sorted(range(len(v)),key=lambda i:v[i]);r=[0]*len(v)
    for k,i in enumerate(s):r[i]=k
    return r
def spearman(a,b):
    ra,rb=rank(a),rank(b);n=len(a)
    return 1-6*sum((x-y)**2 for x,y in zip(ra,rb))/(n*(n*n-1))
def score(w,x):return sum(a*b for a,b in zip(w,x))/sum(w)
y=[T[t] for _,t,_ in CAL]
best=None
# order-respecting weight families: w_i = base^(-i) style, plus linear
for name,w in [("linear",[8,7,6,5,4,3,2,1])]+[(f"geo{b}",[b**(-i) for i in range(8)]) for b in (1.1,1.2,1.3,1.4,1.5,1.7,2.0)]:
    s=[score(w,x) for _,_,x in CAL]
    r=spearman(s,y)
    print(name,round(r,3))
    if not best or r>best[0]:best=(r,name,w)
print("best",best[1],round(best[0],3))
w=best[2]
s=[score(w,x) for _,_,x in CAL]
for t in "SABCDF":
    v=[sc for sc,(_,tt,_) in zip(s,CAL) if tt==t];print(t,[round(a,2) for a in v])

print("--- food-heavier + breadth variants")
base=[1.1**(-i) for i in range(8)]
for fm in (1.0,1.5,2.0,2.5,3.0):
  for bp in (0,0.1,0.2):
    w=base[:];w[0]*=fm
    s=[score(w,x)-bp*sum(1 for v in x[:6] if v<5) for _,_,x in CAL]
    print(fm,bp,round(spearman(s,y),3))
