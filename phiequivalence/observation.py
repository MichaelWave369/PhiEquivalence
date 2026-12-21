"""Bounded observer-relative, exact scalar projections and finite lookup."""
from itertools import combinations
from .objects import fields,array,rat,qstr
from .wire import ident,digest

def read_value(obj, spec):
    f=fields(spec,("id","kind","index"))
    ident(f["id"]);k=f["kind"];i=f["index"]
    if type(i) is not int or i<0 or i>=64:raise ValueError("observer index bound")
    if k=="coordinate" and obj.kind=="vector":
        return obj.value[i] if i<len(obj.value) else None
    if k=="recurrence_state" and obj.kind=="recurrence":
        return obj.value[1][i] if i<len(obj.value[1]) else None
    if k=="contains_vertex_ordinal" and obj.kind=="graph":
        v=obj.value[0]
        return v[i] if i<len(v) else None
    if k=="value" and i==0 and obj.kind in ("integer","rational"):
        return qstr(rat(obj.value))
    return None

def specs(options):
    rows=array(fields(options,("observers",))["observers"],10)
    ids=[ident(fields(x,("id","kind","index"))["id"]) for x in rows]
    if len(set(ids))!=len(ids):raise ValueError("duplicate observer")
    # Ordering is scope-significant, though equality is independent of order.
    return rows

def pair(a,b,options):
    if a.domain!=b.domain:raise ValueError("observation domains differ")
    if a.kind=="graph" and a.value[2]!=b.value[2]:raise ValueError("observation graph signatures differ")
    if a.kind=="recurrence" and a.value[2]!=b.value[2]:raise ValueError("observation recurrence signatures differ")
    rows=specs(options)
    findings=tuple((s["id"],read_value(a,s),read_value(b,s)) for s in rows)
    mismatch=tuple(k for k,x,y in findings if x is not None and y is not None and x!=y)
    missing=tuple(k for k,x,y in findings if x is None or y is None)
    result=False if mismatch else None if missing else True
    return result,{"scope_sha256":digest(rows),"findings":findings,"missing":missing,"differing":mismatch,
                  "vacuous":not rows,"identity_not_asserted":True}

def partition(objects,observers):
    xs=array(objects,64,1);rows=specs({"observers":observers})
    exemplar=xs[0]
    if any(a.domain!=exemplar.domain or a.kind=="graph" and a.value[2]!=exemplar.value[2]
           or a.kind=="recurrence" and a.value[2]!=exemplar.value[2] for a in xs):
        raise ValueError("partition requires same domain, units and structure signature")
    out={}
    ids=[a.identity for a in xs]
    if len(set(ids))!=len(ids):raise ValueError("duplicate population identity")
    for a in xs:
        t=tuple(read_value(a,s) for s in rows)
        if None in t:return {"verdict":"UNKNOWN","classes":(),"missing_object":a.identity,"scope_sha256":digest(rows)}
        out.setdefault(t,[]).append(a.identity)
    return {"verdict":"ESTABLISHED_IN_SCOPE","classes":tuple(sorted(tuple(sorted(v)) for v in out.values())),
            "scope_sha256":digest(rows),"vacuous":not rows}

def minimal_distinguishing(objects,observers,budget=128):
    xs=array(objects,64,1);rows=specs({"observers":observers})
    if type(budget) is not int or not 1<=budget<=1024:raise ValueError("search budget")
    count=0
    for n in range(len(rows)+1):
        for combo in combinations(rows,n):
            if count>=budget:return {"verdict":"UNKNOWN","reason":"BUDGET_EXHAUSTED","evaluated":count}
            count+=1;p=partition(xs,combo)
            if p["verdict"]=="ESTABLISHED_IN_SCOPE" and all(len(a)==1 for a in p["classes"]):
                return {"verdict":"ESTABLISHED_IN_SCOPE","observer_ids":tuple(r["id"] for r in combo),
                        "evaluated":count,"minimal_within_total_complete_defined_candidates":True}
    return {"verdict":"UNKNOWN","reason":"NO_TOTAL_DISTINGUISHING_SUBSET_IN_DECLARED_LIST","evaluated":count}
