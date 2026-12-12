"""Exact local fixed-order depth-state construction. Python standard library.
No cross-metal or cross-batch constraints other than a product of target families.
One feasible witness per state is represented compactly, materialized on request.
"""
from itertools import combinations
from dataclasses import dataclass

@dataclass
class Family:
    order0: tuple
    order1: tuple
    H: frozenset
    T: frozenset
    k: int
    q: int
    def __init__(self, o0,o1,H,T,k,q):
        self.order0=tuple(o0); self.order1=tuple(o1); self.H=frozenset(H); self.T=frozenset(T); self.k=k; self.q=q
        self.n=len(self.order0); S=set(self.order0)
        if not self.n or len(S)!=self.n or len(self.order1)!=self.n or set(self.order1)!=S: raise ValueError('orders must be permutations of the same nonempty distinct IDs')
        if self.H & self.T or not (self.H|self.T) <= S: raise ValueError('invalid target partition')
        if type(k)!=int or type(q)!=int or not 0<=k<=len(self.T) or not 1<=q<=len(self.H)+k: raise ValueError('invalid cardinality or recovery count')
        self.r0={i:j for j,i in enumerate(self.order0,1)};self.r1={i:j for j,i in enumerate(self.order1,1)}
    def depth(self,C):
        ds=[]
        for o in (self.order0,self.order1):
            hits=0
            for j,i in enumerate(o,1):
                hits+=i in C
                if hits==self.q:ds.append(j);break
        if len(ds)!=2:raise ValueError("insufficient target members")
        return tuple(ds)
    def states(self):
        if self.k==0 or self.k==len(self.T):
            C=self.H|(self.T if self.k else frozenset())
            pair=self.depth(C)
            return {pair:None}
        n=self.n; H=self.H; T=self.T; p0=self.r0;p1=self.r1; k=self.k;q=self.q
        # Inclusive prefix counts indexed by count of initial positions (0..n).
        grid=[[0]*(n+1) for _ in range(n+1)]
        for i in T:grid[p0[i]][p1[i]]=1
        for a in range(1,n+1):
            row=grid[a]; prev=grid[a-1]; run=0
            for b in range(1,n+1):run+=row[b];row[b]=prev[b]+run
        h0=[0];h1=[0]
        for i in self.order0:h0.append(h0[-1]+(i in H))
        for i in self.order1:h1.append(h1[-1]+(i in H))
        P={}; HT=H|T; nt=len(T)
        for a,e0 in enumerate(self.order0,1):
            if e0 not in HT:continue
            for b,e1 in enumerate(self.order1,1):
                if e1 not in HT:continue
                F={e0,e1}&T;s=k-len(F)
                if s<0 or s>nt-len(F):continue
                u=q-1-h0[a-1]-sum(p0[i]<a for i in F)
                v=q-1-h1[b-1]-sum(p1[i]<b for i in F)
                if not 0<=u<=s or not 0<=v<=s:continue
                N11=grid[a-1][b-1];N10=grid[a-1][n]-N11;N01=grid[n][b-1]-N11;N00=nt-N11-N10-N01
                caps=[N00,N01,N10,N11]
                for i in F:caps[2*int(p0[i]<a)+int(p1[i]<b)]-=1
                N00,N01,N10,N11=caps
                lo=max(0,u-N10,v-N01,u+v-s);hi=min(N11,u,v,N00+u+v-s)
                if lo<=hi:P[a,b]=lo
        if not P:raise AssertionError('nonempty target family has no states')
        return P
    def witness(self,pair,x):
        if x is None:
            C=self.H|(self.T if self.k else frozenset());return C
        a,b=pair; F={self.order0[a-1],self.order1[b-1]}&self.T;s=self.k-len(F);A=self.H|F
        u=self.q-1-sum(self.r0[i]<a for i in A);v=self.q-1-sum(self.r1[i]<b for i in A)
        count=[s-u-v+x,v-x,u-x,x];C=set(A)
        for i in self.order0:
            if i in self.T and i not in F:
                j=2*int(self.r0[i]<a)+int(self.r1[i]<b)
                if count[j]>0:C.add(i);count[j]-=1
        assert count==[0]*4 and len(C)==len(self.H)+self.k
        return frozenset(C)

def exhaustive(o0,o1,H,T,k,q):
    """Independent oracle: combinations and prefix scan; no rank-grid criterion."""
    P={}
    for subset in combinations(T,k):
        C=set(H)|set(subset);ds=[]
        for o in (o0,o1):
            hits=0
            for j,i in enumerate(o,1):
                hits+=i in C
                if hits==q:ds.append(j);break
        P.setdefault(tuple(ds),frozenset(C))
    return P

def max_join(A,B,n):
    """Return attainable maxima with one pair of predecessor states per result.
    Four possible owners of coordinate maxima; rectangle witnesses precomputed.
    Sparse/small fast path is exact Cartesian joining with <= n*n candidates.
    """
    if len(A)*len(B)<=(n+1)**2:
        out={}
        for a in A:
            for b in B:out.setdefault((max(a[0],b[0]),max(a[1],b[1])),(a,b))
        return out
    def prep(S):
        rows=[None]*(n+1);cols=[None]*(n+1);rect=[[None]*(n+1) for _ in range(n+1)]
        for a,b in S:
            if rows[a] is None or b<rows[a][1]:rows[a]=(a,b)
            if cols[b] is None or a<cols[b][0]:cols[b]=(a,b)
            rect[a][b]=(a,b)
        for a in range(n+1):
            for b in range(n+1):
                if rect[a][b] is None:
                    rect[a][b]=(rect[a-1][b] if a else None) or (rect[a][b-1] if b else None)
        return rows,cols,rect
    ar,ac,ap=prep(A);br,bc,bp=prep(B);out={}
    for x in range(n+1):
        for y in range(n+1):
            p=x,y
            if p in A and bp[x][y] is not None:out[p]=(p,bp[x][y])
            elif p in B and ap[x][y] is not None:out[p]=(ap[x][y],p)
            elif ar[x] is not None and ar[x][1]<=y and bc[y] is not None and bc[y][0]<=x:out[p]=(ar[x],bc[y])
            elif br[x] is not None and br[x][1]<=y and ac[y] is not None and ac[y][0]<=x:out[p]=(ac[y],br[x])
    return out

def joint(families):
    if not families:raise ValueError('nonempty metal panel required')
    f0=families[0];n=f0.n
    if any(f.order0!=f0.order0 or f.order1!=f0.order1 for f in families):raise ValueError('common pair of orders required')
    P=[];back=[];V={(0,0):None}
    for f in families:
        p=f.states();P.append(p);V=max_join(V,p,n);back.append(V)
    return V,P,back

def joint_witness(families,pair,P,back):
    out=[]
    for i in range(len(families)-1,-1,-1):
        pair,local=back[i][pair];out.append(families[i].witness(local,P[i][local]))
    assert pair==(0,0)
    return out[::-1]

def released(d,n,ell):
    if type(ell)!=int or ell<1:raise ValueError('positive integer release size required')
    return min(n,ell*((d+ell-1)//ell))

def bounds(V,n,ell):
    pairs={p:released(p[0],n,ell)-released(p[1],n,ell) for p in V}
    lo=min(pairs.values());hi=max(pairs.values());return lo,hi,min(p for p in pairs if pairs[p]==lo),min(p for p in pairs if pairs[p]==hi)
