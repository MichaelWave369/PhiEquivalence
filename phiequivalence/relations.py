"""Candidate evidence for explicit, bounded mathematical propositions."""
from fractions import Fraction
from itertools import permutations,product
from math import factorial
from .objects import parse as object_of,rat,qstr,fields,array
from .wire import ident,digest
from .invariants import agreement,graph_degrees
from .maps import parse as map_of,Domain,verify_inverse

REQUEST="phiequivalence.request.v1"
RESULT="phiequivalence.result.v1"
RELATIONS=("identity","exact_value","bijection","graph_isomorphism","invariant_agreement","one_way","observation","approximate")

def quotient(points,pairs):
    ids=tuple(sorted(ident(v) for v in array(points,64)))
    if len(ids)!=len(set(ids)):raise ValueError("duplicate quotient point")
    r=set()
    for e in array(pairs,4096):
        a,b=array(e,2,2)
        if a not in ids or b not in ids:raise ValueError("relation endpoint outside scope")
        r.add((a,b))
    for x in ids:
        if (x,x) not in r: return {"status":"REFUSED","counterexample":("not_reflexive",x)}
    for x,y in sorted(r):
        if (y,x) not in r: return {"status":"REFUSED","counterexample":("not_symmetric",x,y)}
    targets={x:{y for a,y in r if a==x} for x in ids}
    for x in ids:
        for y in sorted(targets[x]):
            if not targets[y]<=targets[x]:
                return {"status":"REFUSED","counterexample":("not_transitive",x,y,min(targets[y]-targets[x]))}
    classes=tuple(sorted({tuple(sorted(t)) for t in targets.values()}))
    return {"status":"EXACT_FINITE_CLASSES","classes":classes,"projection":{x:i for i,c in enumerate(classes) for x in c}}

def bounded_graph(g,h,budget):
    av,ae,ad=g;bv,be,bd=h
    if ad!=bd or len(av)!=len(bv) or len(ae)!=len(be) or graph_degrees(g)!=graph_degrees(h):
        return False,{"necessary_structure_mismatch":True}
    def profile(v,edges,directed):
        return (sum(a==v for a,b in edges),sum(b==v for a,b in edges)) if directed else (sum(v in e for e in edges),)
    left={};right={}
    for v in av:left.setdefault(profile(v,ae,ad),[]).append(v)
    for v in bv:right.setdefault(profile(v,be,bd),[]).append(v)
    keys=sorted(left)
    size=1
    for k in keys:size*=factorial(len(left[k]))
    # Isomorphism never needs to match a vertex of another degree signature.
    if size>budget:return None,{"search_space":size,"limit":budget,"searched":0}
    t=set(be)
    for rounds in product(*(permutations(right[k]) for k in keys)):
        w={a:b for k,ys in zip(keys,rounds) for a,b in zip(left[k],ys)}
        got={(w[a],w[b]) if ad else tuple(sorted((w[a],w[b]))) for a,b in ae}
        if got==t:return True,{"vertex_map":tuple(sorted(w.items())),"signature_permutations":size}
    return False,{"exhausted_signature_permutations":size}

def request(d):
    q=fields(d,("schema","id","relation","source","target","options","budget","assumptions"))
    if q["schema"]!=REQUEST or type(q["options"]) is not dict or type(q["assumptions"]) not in (list,tuple):
        raise ValueError("invalid request schema")
    ident(q["id"])
    if not isinstance(q["relation"],str):raise ValueError("invalid relationship")
    if type(q["budget"]) is not int or not 1<=q["budget"]<=50_000:raise ValueError("search budget")
    for x in array(q["assumptions"],8):ident(x)
    return q,object_of(q["source"]),object_of(q["target"])

def evaluate(d):
    """All replies are CANDIDATE; independent checker lives separately."""
    try:q,a,b=request(d)
    except (ValueError,TypeError,KeyError) as e:return {"schema":RESULT,"verdict":"INVALID_REQUEST","reason":str(e),"verification":"CANDIDATE","authority":"none"}
    r=q["relation"];o=q["options"]
    v=None;cls="NOT_CHECKED";w={"reason":"UNSUPPORTED_RELATION"}
    if q["assumptions"]:
        w={"reason":"EXTERNAL_ASSUMPTION_NOT_EVALUATED"}
    elif r in RELATIONS:
        try:
            if r=="identity":
                fields(o,())
                v=a.artifact_digest==b.artifact_digest;w={"same_artifact":v};cls="EXACT_REPLAY"
            elif r=="exact_value":
                fields(o,())
                v=a.same_value(b);w={"same_declared_value":v,"domain_equal":a.domain==b.domain};cls="EXACT_REPLAY"
            elif r=="invariant_agreement":
                names=fields(o,("names",))["names"];array(names,8,1)
                findings=agreement(a,b,names);v=all(z["agrees"] for z in findings)
                w={"invariants":findings,"promotion":False};cls="EXACT_REPLAY"
            elif r=="graph_isomorphism":
                fields(o,())
                if a.domain!=b.domain or a.kind!="graph":raise ValueError("graph domains or units differ")
                v,w=bounded_graph(a.value,b.value,q["budget"]);cls="EXHAUSTIVE_FINITE" if v is False and "exhausted_signature_permutations" in w else "EXACT_REPLAY" if v is not None else "NOT_CHECKED"
            elif r in ("bijection","one_way"):
                f=map_of(fields(o,("map",))["map"])
                if a.kind!="finite_set" or b.kind!="finite_set" or f.source!=Domain.of(a) or f.target!=Domain.of(b):
                    raise ValueError("declared finite map endpoints mismatch")
                witness=f.witness()
                if r=="bijection":
                    v=witness["inverse_available"] and verify_inverse(f,f.inverse())
                    w={**witness,"verified_scope":"declared finite endpoints"}
                else:
                    v=True;w={**witness,"direction":"source_to_target","inverse_not_asserted":True}
                cls="EXACT_REPLAY"
            elif r=="approximate":
                t=rat(fields(o,("tolerance",))["tolerance"])
                if a.domain!=b.domain or a.kind not in ("integer","rational") or t<0:raise ValueError("bounded same-unit scalar distance required")
                distance=abs(rat(a.value)-rat(b.value));v=distance<=t;cls="EXACT_REPLAY"
                w={"distance":qstr(distance),"tolerance":qstr(t),"metric":"absolute_distance","exact_equality_not_asserted":True}
            elif r=="observation":
                # The R08 feature installs the declarative finite-observation lane.
                from .observation import pair
                v,w=pair(a,b,o);cls="EXACT_REPLAY" if v is not None else "NOT_CHECKED"
        except (ValueError,TypeError,KeyError,ImportError) as e:w={"reason":str(e)};v=None;cls="NOT_CHECKED"
    return {"schema":RESULT,"request_sha256":digest(q),"source_sha256":a.artifact_digest,"target_sha256":b.artifact_digest,
            "relation":r,"verdict":"UNKNOWN" if v is None else "ESTABLISHED_IN_SCOPE" if v else "REFUTED_IN_SCOPE",
            "evidence_class":cls,"verification":"CANDIDATE","witness":w,"authority":"none"}
