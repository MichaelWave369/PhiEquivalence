"""Exact finite fibers and rational linear observation solving."""
from fractions import Fraction as Q
from .objects import array,matrix,rat,qstr
from .lin import rref
from .maps import Map

def finite_fiber(mapping,value):
    if not isinstance(mapping,Map) or mapping.source.kind!="finite_set" or mapping.target.kind!="finite_set":
        raise ValueError("finite mapping required")
    if value not in mapping.target.shape:raise ValueError("observation outside codomain")
    keys=set(dict(mapping.args)) if mapping.kind=="table" else set(mapping.source.shape)
    candidates=tuple(x for x in mapping.source.shape if x in keys and mapping.image(x)==value)
    return {"classification":"COMPLETE_ON_DECLARED_DEFINED_DOMAIN","fiber":candidates,
            "missing_definedness":tuple(x for x in mapping.source.shape if x not in keys),
            "result":"NONE" if not candidates else "UNIQUE" if len(candidates)==1 else "MULTIPLE"}

def same_point(x,y):
    return len(x)==len(y) and all(a==b for a,b in zip(x,y))

def raw_apply(a,x):
    # Independent plug-in check with a simple dot loop, not row reduction.
    return tuple(sum((a[i][j]*x[j] for j in range(len(x))),Q()) for i in range(len(a)))

def solve(a,observed):
    rows=matrix(a);n=len(rows[0])
    y=tuple(rat(t) for t in array(observed,len(rows),len(rows)))
    augmented=tuple(tuple(row)+(v,) for row,v in zip(rows,y))
    result,pivot,_=rref(augmented,n)
    if any(not any(row[:-1]) and row[-1] for row in result):
        return {"verdict":"NONE","rank":len(pivot),"dimension":n,"contradiction":"zero row with nonzero RHS",
                "uniqueness_asserted":False}
    free=tuple(i for i in range(n) if i not in pivot)
    x=[Q()]*n
    for i,k in enumerate(pivot):x[k]=result[i][-1]
    basis=[]
    for d in free:
        v=[Q()]*n;v[d]=Q(1)
        for i,k in enumerate(pivot):v[k]=-result[i][d]
        basis.append(tuple(v))
    if not same_point(raw_apply(rows,x),y) or any(any(raw_apply(rows,b)) for b in basis):
        raise AssertionError("independent reconstruction witness failed")
    return {"verdict":"MULTIPLE" if free else "UNIQUE","rank":len(pivot),"dimension":n,
            "particular":tuple(qstr(v) for v in x),
            "kernel_basis":tuple(tuple(qstr(a) for a in b) for b in basis),"free_columns":free,
            "uniqueness_asserted":not free,"domain":"rational vectors"}

def intersect_linear(parts):
    constraints=array(parts,12,1)
    combined=[];observed=[];width=None
    for item in constraints:
        a,y=array(item,2,2)
        a=matrix(a)
        if width is not None and width!=len(a[0]):raise ValueError("incompatible observation domains")
        width=len(a[0]);combined.extend(tuple(qstr(t) for t in row) for row in a)
        observed.extend(array(y,len(a),len(a)))
        if len(combined)>12:raise ValueError("combined constraint bound")
    return solve(combined,observed)
