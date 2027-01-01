import glob,json,random,re
try: from mecha import Mecha
except ImportError: Mecha=None; print('mecha is not installed: command syntax not checked')
mc=Mecha and Mecha(); bad=0
for f in glob.glob('datapack/data/backrooms/function/**/*.mcfunction',recursive=True) if mc else ():
    for n,l in enumerate(open(f,encoding='utf-8').read().splitlines(),1):
        if not l or l[0] in '#$': continue
        try: mc.parse(l)
        except Exception as e: bad+=1; print(f,n,l,str(e)[:200])
if mc: print('command errors:',bad)

# journals: the pages fit in a book, and every clue is in the right books
import journals
journals.check()
for c in journals.COLOURS:
    for k,what in (('f','long walk'),('w','wing'),('t','turn'),('s','paces after the turn')):
        who=[j['author'] for j in journals.JOURNALS if any(f'$({c}_{k})' in p for p in j['pages'])]
        honest=[w_ for w_ in who if w_!='Corin Vale']
        assert honest,(c,what,'is only known to Corin')
    first={j['author'] for j in journals.JOURNALS if any(f'$({c}_w)' in p for p in j['pages'])}-{'Corin Vale'}
    second={j['author'] for j in journals.JOURNALS if any(f'$({c}_t)' in p for p in j['pages'])}-{'Corin Vale'}
    assert not first&second,(c,'one journal gives the whole way')
assert sum('$(blue_x)' in p for j in journals.JOURNALS for p in j['pages'])==1
# functions: the game refuses a $ line without a variable, and a missing function fails in silence
have={re.sub(r'^.*?/function/','',f.replace(chr(92),'/'))[:-11] for f in glob.glob('datapack/data/backrooms/function/**/*.mcfunction',recursive=True)}
for f in glob.glob('datapack/data/backrooms/function/**/*.mcfunction',recursive=True):
    for n,l in enumerate(open(f,encoding='utf-8').read().splitlines(),1):
        assert l[:1]!='$' or '$(' in l,(f,n,'macro line without a variable')
        if l[:1]=='#': continue
        for x in re.findall(r'(?:run|if|unless|^)\$? ?function backrooms:([a-z0-9_/]+)(?!\$)',l):
            assert x in have or '$(' in l,(f,n,x,'does not exist')
# loot: JSON numbers would turn into bytes and the flashlight would not know its batteries
for f in glob.glob('datapack/data/backrooms/loot_table/*.json'):
    for x in re.findall(r'"minecraft:custom_data": (.)',json.dumps(json.load(open(f,encoding='utf-8')))): assert x=='"',(f,'custom_data must be SNBT text')
print('journals, functions and loot: ok')

def w(v): return (v+2**31)%2**32-2**31
src=[l.split() for l in open('datapack/data/backrooms/function/math/is_portal.mcfunction',encoding='utf-8') if l.startswith('scoreboard')]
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
