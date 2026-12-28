import glob,random,re
from mecha import Mecha
mc=Mecha(); bad=0
for f in glob.glob('datapack/data/backrooms/function/**/*.mcfunction',recursive=True):
    for n,l in enumerate(open(f).read().splitlines(),1):
        if not l or l[0] in '#$': continue
        try: mc.parse(l)
        except Exception as e: bad+=1; print(f,n,l,str(e)[:200])
print('command errors:',bad)
def w(v): return (v+2**31)%2**32-2**31
src=[l.split() for l in open('datapack/data/backrooms/function/math/is_portal.mcfunction') if l.startswith('scoreboard')]
con={'#10':10,'#mx':73856093,'#mz':19349663,'#mh':1103515245,'#add':12345,'#65536':65536}
def portal(x,z,seed,density=10):
    s=dict(con,**{'#seed':seed,'#cx':x//10,'#cz':z//10,'#lx':x%10,'#lz':z%10})
    for p in src:
        a,op,b=p[3],p[5],p[6]
        x_,y=s.get(a,0),s[b]
        s[a]=w({'=':lambda:y,'+=':lambda:x_+y,'*=':lambda:x_*y,'/=':lambda:x_//y,'%=':lambda:x_%y}[op]())
    return s['#a']<density
counts=set(); pats=set()
for t in range(3000):
    cx,cz,seed=random.randint(-3000000,3000000),random.randint(-3000000,3000000),random.randint(1,2000000000)
    p=frozenset((i,k) for i in range(10) for k in range(10) if portal(cx*10+i,cz*10+k,seed))
    counts.add(len(p)); pats.add(p)
print('portals per cell:',counts,'distinct layouts:',len(pats),'of 3000')
