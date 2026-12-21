"""Named invariant checks; agreement alone never upgrades the relation."""
from dataclasses import dataclass
from .lin import determinant, inverse,matmul,rref
from .objects import matrix,qstr

@dataclass(frozen=True)
class Invariant:
    name:str
    kind:str
    valid_under:str
    complete:bool=False

INVARIANTS={k.name:k for k in [
    Invariant("cardinality","finite_set","finite_bijection",True),
    Invariant("trace","matrix","rational_similarity"),
    Invariant("determinant","matrix","rational_similarity"),
    Invariant("rank","matrix","invertible_left_right"),
    Invariant("coefficients","polynomial","equal_ordered_variables"),
    Invariant("degree_multiset","graph","graph_isomorphism"),
    Invariant("state_dimension","recurrence","same_recurrence_signature"),
    Invariant("orientation_sign","matrix","rational_similarity")
]}

def graph_degrees(graph):
    verts,edges,directed=graph
    if directed:
        return tuple(sorted((sum(b==v for a,b in edges),sum(a==v for a,b in edges)) for v in verts))
    return tuple(sorted(sum(v in edge for edge in edges) for v in verts))

def feature(obj,name):
    i=INVARIANTS.get(name)
    if i is None or obj.kind!=i.kind:raise ValueError("unsupported invariant domain")
    if name=="cardinality":return len(obj.value)
    if name=="degree_multiset":return graph_degrees(obj.value)
    if name=="coefficients":return obj.value
    if name=="state_dimension":return len(obj.value[1])
    m=matrix(obj.value)
    if name=="rank":return len(rref(m)[1])
    if len(m)!=len(m[0]):raise ValueError("square matrix needed")
    if name=="trace":return qstr(sum(m[j][j] for j in range(len(m))))
    d=determinant(m)
    return qstr(d) if name=="determinant" else (d>0)-(d<0)

def agreement(a,b,names):
    if a.domain!=b.domain:raise ValueError("invariants do not coerce domains or units")
    if a.kind=="graph" and a.value[2]!=b.value[2]:raise ValueError("graph signature mismatch")
    if a.kind=="recurrence" and a.value[2]!=b.value[2]:raise ValueError("recurrence signatures differ")
    if a.kind=="polynomial" and a.value[0]!=b.value[0]:raise ValueError("variable order mismatch")
    findings=[]
    for n in names:
        x,y=feature(a,n),feature(b,n)
        findings.append({"name":n,"source":x,"target":y,"agrees":x==y,
                         "complete_for_declared_structure":INVARIANTS[n].complete})
    return findings

def similarity(a,b,p):
    if a.domain!=b.domain or a.kind!="matrix":raise ValueError("rational same-unit matrices required")
    x,y,u=matrix(a.value),matrix(b.value),matrix(p)
    if len(x)!=len(y) or any(len(v)!=len(x) for v in (*x,*y)) or len(u)!=len(x):
        raise ValueError("similarity dimensions")
    transformed=matmul(matmul(inverse(u),x),u)
    return {"witness_valid":transformed==y,"invariants":agreement(a,b,("trace","determinant","rank","orientation_sign"))}
