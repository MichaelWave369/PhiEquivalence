"""Bounded exact rational linear algebra: no finite-field or crypto domain."""
from fractions import Fraction as Q

def transpose(a): return tuple(zip(*a))
def matmul(a,b):
    if not a or not b or len(a[0])!=len(b):raise ValueError("matrix dimension mismatch")
    return tuple(tuple(sum((x*y for x,y in zip(row,col)),Q()) for col in transpose(b)) for row in a)
def eye(n):return tuple(tuple(Q(i==j) for j in range(n)) for i in range(n))
def matvec(a,x):
    if not a or len(a[0])!=len(x):raise ValueError("vector dimension mismatch")
    return tuple(sum((v*w for v,w in zip(r,x)),Q()) for r in a)
def bounded(x):
    if max(x.numerator.bit_length(),x.denominator.bit_length())>2048:raise ValueError("intermediate arithmetic exceeded")
    return x
def rref(a,left=None):
    x=[list(map(Q,row)) for row in a]
    if not x or not x[0] or any(len(row)!=len(x[0]) for row in x):raise ValueError("invalid matrix")
    width=len(x[0]);stop=width if left is None else left
    pivot=[];sign=1;factor=Q(1)
    for col in range(stop):
        row=len(pivot)
        first=next((r for r in range(row,len(x)) if x[r][col]),None)
        if first is None:continue
        if first!=row:x[first],x[row]=x[row],x[first];sign=-sign
        base=x[row][col];factor=bounded(factor*base)
        x[row]=[bounded(v/base) for v in x[row]]
        for i,t in enumerate(x):
            if i==row or not t[col]:continue
            k=t[col];x[i]=[bounded(v-k*w) for v,w in zip(t,x[row])]
        pivot.append(col)
        if len(pivot)==len(x):break
    return tuple(tuple(r) for r in x),tuple(pivot),sign*factor
def inverse(a):
    n=len(a)
    if n==0 or any(len(r)!=n for r in a):raise ValueError("inverse requires square matrix")
    result,piv,_=rref(tuple(tuple(r)+u for r,u in zip(a,eye(n))),n)
    if len(piv)!=n:raise ValueError("singular matrix")
    b=tuple(r[n:] for r in result)
    if matmul(a,b)!=eye(n) or matmul(b,a)!=eye(n):raise AssertionError("inverse witness failed")
    return b
def determinant(a):
    n=len(a)
    if n==0 or any(len(r)!=n for r in a):raise ValueError("determinant requires square matrix")
    _,piv,d=rref(a)
    return d if len(piv)==n else Q()
