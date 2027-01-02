import struct,gzip
# value = (type, python value); compound = dict name->(type,value); list = (elemtype,[values])
F={1:'>b',2:'>h',3:'>i',4:'>q',5:'>f',6:'>d'}
class R:
    def __init__(s,b): s.b=b; s.p=0
    def u(s,f): n=struct.calcsize(f); v=struct.unpack_from(f,s.b,s.p)[0]; s.p+=n; return v
    def s(s_): n=s_.u('>H'); v=s_.b[s_.p:s_.p+n]; s_.p+=n; return v.decode('utf-8')
    def v(s,t):
        if t in F: return s.u(F[t])
        if t==8: return s.s()
        if t in(7,11,12): n=s.u('>i'); f={7:'>b',11:'>i',12:'>q'}[t]; return [s.u(f) for _ in range(n)]
        if t==9: e=s.u('>b'); n=s.u('>i'); return (e,[s.v(e) for _ in range(n)])
        d={}
        while 1:
            k=s.u('>b')
            if k==0: return d
            n=s.s(); d[n]=(k,s.v(k))
def w(t,v):
    if t in F: return struct.pack(F[t],v)
    if t==8: e=v.encode(); return struct.pack('>H',len(e))+e
    if t in(7,11,12): return struct.pack('>i',len(v))+b''.join(struct.pack({7:'>b',11:'>i',12:'>q'}[t],x) for x in v)
    if t==9: return struct.pack('>bi',v[0],len(v[1]))+b''.join(w(v[0],x) for x in v[1])
    return b''.join(struct.pack('>b',k)+w(8,n)+w(k,x) for n,(k,x) in v.items())+b'\0'
def load(p): r=R(gzip.open(p).read()); assert r.u('>b')==10; r.s(); return r.v(10)
def save(p,d):
    with gzip.GzipFile(p,'wb',mtime=0) as f: f.write(b'\x0a\0\0'+w(10,d))   # same file every time
