import itertools as it,random,json,collections,platform,sys,time
from paired_depth import *
qa=collections.Counter(); rng=random.Random(1122026);t0=time.perf_counter()
def validate(f,p,C):
    assert f.H<=C<=f.H|f.T and len(C&f.T)==f.k
    ds=[]
    for o in (f.order0,f.order1):
        hits=0
        for j,i in enumerate(o,1):
            hits+=i in C
            if hits==f.q:ds.append(j);break
    assert tuple(ds)==p,(p,C,ds)
    qa['witnesses']+=1

def check(o0,o1,H,T,k,q,label):
    f=Family(o0,o1,H,T,k,q);p=f.states();ref=exhaustive(o0,o1,H,T,k,q)
    assert set(p)==set(ref),(o0,o1,H,T,k,q,set(p)^set(ref))
    qa[label]+=1;qa['candidate_pairs_compared']+=len(o0)**2
    for z,x in p.items():validate(f,z,f.witness(z,x))
    for ell in (1,2,4,len(o0)+1):
        assert bounds(p,len(o0),ell)==bounds(ref,len(o0),ell);qa['release_checks']+=1
    return f,ref
# Exhaustive relative permutations: identity first order w.l.o.g.; H,T,excluded ternary labels.
for n in range(1,5):
    o0=tuple(range(n))
    for o1 in it.permutations(o0):
        for partition in it.product(range(3),repeat=n):
            H=[i for i in o0 if partition[i]==1];T=[i for i in o0 if partition[i]==2]
            for k in range(len(T)+1):
                for q in range(1,len(H)+k+1):check(o0,o1,H,T,k,q,'exhaustive_single')
for case in range(2000):
    n=rng.randint(1,14);o0=list(range(n));rng.shuffle(o0);o1=rng.sample(o0,n);H=[];T=[]
    for i in o0:
        c=rng.randrange(3)
        if c==1:H.append(i)
        if c==2:T.append(i)
    k=rng.randint(0,len(T));
    if not len(H)+k:T=list(o0);k=1
    check(o0,o1,H,T,k,rng.randint(1,len(H)+k),'random_single')
# Independent brute max-join vs dense formula on every nonempty subset of 2x2 grid,
# plus random dense state sets, and validate returned predecessor pairs.
def check_join(A,B,n):
    V=max_join(A,B,n);r={(max(a[0],b[0]),max(a[1],b[1])) for a in A for b in B};assert set(V)==r
    for p,(a,b) in V.items():assert a in A and b in B and p==(max(a[0],b[0]),max(a[1],b[1]));qa['merge_witnesses']+=1
    qa['merge_checks']+=1
G=list(it.product(range(2),repeat=2));sets=[set(it.compress(G,[(i>>j)&1 for j in range(4)])) for i in range(1,16)]
for A in sets:
    for B in sets:check_join(A,B,1)
for _ in range(1000):
    n=rng.randint(2,12);G=list(it.product(range(n+1),repeat=2));A=set(rng.sample(G,rng.randint(1,len(G))));B=set(rng.sample(G,rng.randint(1,len(G))));check_join(A,B,n)
for _ in range(500):
    n=rng.randint(2,9);o0=list(range(n));o1=rng.sample(o0,n);fs=[];refs=[];h=rng.randint(1,n);q=rng.randint(1,h)
    for m in range(rng.randint(2,4)):
        chem=[rng.randrange(3) for i in o0];cut=sorted(chem,reverse=True)[h-1];H=[i for i in o0 if chem[i]>cut];T=[i for i in o0 if chem[i]==cut];f,ref=check(o0,o1,H,T,h-len(H),q,'multimetal_component');fs.append(f);refs.append(ref)
    V,P,B=joint(fs);r={(0,0)}
    for ref in refs:r={(max(a[0],b[0]),max(a[1],b[1])) for a in r for b in ref}
    assert set(V)==r;qa['joint_state_checks']+=1
    for p in V:
        ws=joint_witness(fs,p,P,B);ds=[f.depth(C) for f,C in zip(fs,ws)];assert p==tuple(max(d[j] for d in ds) for j in (0,1));qa['joint_witnesses']+=1
    for ell in (1,2,4,n+1):assert bounds(V,n,ell)==bounds(r,n,ell);qa['joint_release_checks']+=1
for bad in [([1,1],[1,1],[],[1],1,1),([1],[2],[],[1],1,1),([1],[1],[1],[1],1,1),([1],[1],[],[2],1,1),([1],[1],[],[1],2,1),([1],[1],[],[1],1,0),([1],[1],[],[1],0,1),([],[],[],[],0,1)]:
    try:Family(*bad)
    except ValueError:qa['rejected_inputs']+=1
    else:raise AssertionError('invalid input admitted')
print(json.dumps(dict(status='PASS',scope='synthetic algorithm tests; no environmental observations',seed=1122026,exhaustive_scope='all relative permutations and ternary target partitions n=1..4, all valid k and q',counts=dict(qa),python=sys.version,platform=platform.platform(),seconds=time.perf_counter()-t0),indent=2))
