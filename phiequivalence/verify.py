"""Independent PEC verifier. Never imports the candidate issuer or dispatcher."""
from itertools import permutations
from math import factorial
from fractions import Fraction as Q
from .wire import digest,ident,canonical
from .objects import parse as object_of,fields,array,rat,qstr

CHECKER="phiequivalence.independent.v1"

def _exact(a,b):return canonical(a)==canonical(b)
def _graph(raw):
    v=raw["value"]; vertices=tuple(v["vertices"]); kind=v["directed"]
    es=frozenset((a,b) if kind else tuple(sorted((a,b))) for a,b in v["edges"])
    return vertices,es,kind
def _degrees(v,es,d):
    out={a:(0,0) if d else 0 for a in v}
    for a,b in es:
        if d:
            x,y=out[a];out[a]=(x,y+1)
            x,y=out[b];out[b]=(x+1,y)
        else:out[a]+=1;out[b]+=1
    return out
def _graph_check(a,b,o,w,budget):
    fields(o,())
    if a.kind!=b.kind or a.kind!="graph" or a.units!=b.units:raise ValueError("different graph domains")
    u,le,d=_graph(a.wire());v,re,e=_graph(b.wire())
    profile=_degrees(u,le,d);other=_degrees(v,re,e)
    if d!=e or len(u)!=len(v) or len(le)!=len(re) or sorted(profile.values())!=sorted(other.values()):
        return False,"EXACT_REPLAY",{"necessary_structure_mismatch":True}
    groups={}
    for k in u:groups[profile[k]]=groups.get(profile[k],0)+1
    bound=1
    for count in groups.values():bound*=factorial(count)
    if bound>budget:return None,"NOT_CHECKED",None
    def image(m):
        return {(m[x],m[y]) if d else tuple(sorted((m[x],m[y]))) for x,y in le}
    if "vertex_map" in w:
        fields(w,("vertex_map","signature_permutations"))
        pairs=[tuple(array(row,2,2)) for row in array(w["vertex_map"],12)]
        m=dict(pairs)
        if len(pairs)!=len(m) or set(m)!=set(u) or set(m.values())!=set(v) or len(u)!=len(v) or image(m)!=re or w["signature_permutations"]!=bound:
            raise ValueError("structure witness mismatch")
        return True,"EXACT_REPLAY",{"vertex_map":tuple(sorted(m.items())),"signature_permutations":bound}
    # Independent depth-first search assigns one source vertex at a time,
    # instead of the issuer's Cartesian product of prebuilt group permutations.
    def visit(i,m,remaining):
        if i==len(u):return image(m)==re
        x=u[i]
        for y in sorted(remaining):
            if profile[x]!=other[y]:continue
            new=dict(m);new[x]=y
            if visit(i+1,new,remaining-{y}):return True
        return False
    if visit(0,{},set(v)):raise ValueError("refutation contradicted by an isomorphism")
    return False,"EXHAUSTIVE_FINITE",{"exhausted_signature_permutations":bound}

def _matrix_stats(o):
    a=[list(map(rat,r)) for r in o.value]
    n=len(a);m=len(a[0]);rank=0;det=Q(1)
    for j in range(m):
        i=next((k for k in range(rank,n) if a[k][j]),None)
        if i is None:continue
        if i!=rank:a[i],a[rank]=a[rank],a[i];det=-det
        p=a[rank][j];det*=p
        for k in range(rank+1,n):
            factor=a[k][j]/p
            for c in range(j,m):
                a[k][c]-=factor*a[rank][c]
                if max(a[k][c].numerator.bit_length(),a[k][c].denominator.bit_length())>2048:
                    raise ValueError("independent arithmetic bound")
        rank+=1
        if rank==n:break
    d=det if rank==n and n==m else Q()
    result={"rank":rank}
    if n==m:result.update(trace=qstr(sum(rat(o.value[i][i]) for i in range(n))),determinant=qstr(d),orientation_sign=(d>0)-(d<0))
    return result

def _feature(a,n):
    if n=="cardinality" and a.kind=="finite_set":return len(a.value)
    if n=="degree_multiset" and a.kind=="graph":
        v,e,d=_graph(a.wire());return tuple(sorted(_degrees(v,e,d).values()))
    if n=="coefficients" and a.kind=="polynomial":return a.value
    if n=="state_dimension" and a.kind=="recurrence":return len(a.value[1])
    if a.kind=="matrix" and n in ("rank","trace","determinant","orientation_sign"):return _matrix_stats(a)[n]
    raise ValueError("unsupported invariant")

def _table(a,b,r,options):
    if a.kind!="finite_set" or b.kind!="finite_set":raise ValueError("not finite carriers")
    f=fields(fields(options,("map",))["map"],("schema","kind","source","target","args","total"))
    if f["schema"]!="phiequivalence.map.v1" or type(f["total"]) is not bool:raise ValueError("bad map schema")
    for k,ob in (("source",a),("target",b)):
        dom=fields(f[k],("kind","units","shape"))
        if dom["kind"]!="finite_set" or dom["units"]!=ob.units or tuple(sorted(dom["shape"]))!=ob.value:
            raise ValueError("wrong map endpoint")
    if f["kind"]=="identity" and f["args"] is None and f["total"] and a.units==b.units and a.value==b.value:
        pairs=tuple((x,x) for x in a.value)
    elif f["kind"]=="table":pairs=tuple(tuple(array(x,2,2)) for x in array(f["args"],64))
    else:raise ValueError("unsupported finite primitive")
    m=dict(pairs)
    if len(pairs)!=len(m) or not set(m)<=set(a.value) or not set(m.values())<=set(b.value):raise ValueError("wrong table")
    if f["total"] and set(m)!=set(a.value):raise ValueError("totality not witnessed")
    injective=len(set(m.values()))==len(m);onto=set(m.values())==set(b.value)
    witness={"total":f["total"],"injective_on_defined":injective,"onto":onto,"inverse_available":f["total"] and injective and onto}
    if r=="bijection":return witness["inverse_available"],{**witness,"verified_scope":"declared finite endpoints"}
    return True,{**witness,"direction":"source_to_target","inverse_not_asserted":True}

def _sensed(a,s):
    k=s["kind"];i=s["index"]
    if k=="coordinate" and a.kind=="vector":values=a.value
    elif k=="recurrence_state" and a.kind=="recurrence":values=a.value[1]
    elif k=="contains_vertex_ordinal" and a.kind=="graph":values=a.value[0]
    elif k=="value" and not i and a.kind in ("integer","rational"):values=(qstr(rat(a.value)),)
    else:values=()
    return values[i] if i<len(values) else None

def _observed(a,b,o):
    if a.domain!=b.domain or (a.kind in ("graph","recurrence") and a.value[2]!=b.value[2]):raise ValueError("observation signature mismatch")
    s=array(fields(o,("observers",))["observers"],10);labels=set();values=[]
    for row in s:
        row=fields(row,("id","kind","index"));tag=ident(row["id"]);i=row["index"]
        if type(i) is not int or not 0<=i<64 or tag in labels:raise ValueError("bad observer")
        labels.add(tag);values.append((tag,_sensed(a,row),_sensed(b,row)))
    miss=tuple(t for t,x,y in values if x is None or y is None)
    diff=tuple(t for t,x,y in values if x is not None and y is not None and x!=y)
    v=False if diff else None if miss else True
    return v,{"scope_sha256":digest(s),"findings":tuple(values),"missing":miss,"differing":diff,"vacuous":not s,"identity_not_asserted":True}

def _replay(a,b,r,o,w,budget):
    if r=="identity":
        fields(o,());v=_exact(a.wire(),b.wire());return v,"EXACT_REPLAY",{"same_artifact":v}
    if r=="exact_value":
        fields(o,());de=a.domain==b.domain;v=de and _exact(a.wire()["value"],b.wire()["value"])
        return v,"EXACT_REPLAY",{"same_declared_value":v,"domain_equal":de}
    if r=="graph_isomorphism":return _graph_check(a,b,o,w,budget)
    if r in ("one_way","bijection"):
        v,expected=_table(a,b,r,o);return v,"EXACT_REPLAY",expected
    if r=="approximate":
        if a.domain!=b.domain or a.kind not in ("integer","rational"):raise ValueError("scalar domain mismatch")
        t=rat(fields(o,("tolerance",))["tolerance"])
        if t<0:raise ValueError("negative tolerance")
        dist=abs(rat(a.value)-rat(b.value))
        return dist<=t,"EXACT_REPLAY",{"distance":qstr(dist),"tolerance":qstr(t),"metric":"absolute_distance","exact_equality_not_asserted":True}
    if r=="observation":
        v,expected=_observed(a,b,o);return v,"EXACT_REPLAY" if v is not None else "NOT_CHECKED",expected
    if r=="invariant_agreement":
        if a.domain!=b.domain or (a.kind in ("graph","recurrence") and a.value[2]!=b.value[2]) or (a.kind=="polynomial" and a.value[0]!=b.value[0]):
            raise ValueError("invariant domains or signatures differ")
        result=[]
        for n in array(fields(o,("names",))["names"],8,1):
            x=_feature(a,n);y=_feature(b,n)
            result.append({"name":n,"source":x,"target":y,"agrees":x==y,"complete_for_declared_structure":n=="cardinality"})
        return all(x["agrees"] for x in result),"EXACT_REPLAY",{"invariants":result,"promotion":False}
    return None,"NOT_CHECKED",None

def verify(c):
    try:
        fields(c,("schema","id","checker","request","request_sha256","object_sha256","scope","evidence","formal_reference","authority","sha256"))
        if c["schema"]!="phiequivalence.pec.v1" or c["checker"]!=CHECKER or c["authority"]!="none" or c["formal_reference"] is not None:
            raise ValueError("unsupported scheme, authority or theorem reference")
        if digest({k:v for k,v in c.items() if k!="sha256"})!=c["sha256"]:raise ValueError("certificate integrity")
        q=fields(c["request"],("schema","id","relation","source","target","options","budget","assumptions"));ident(q["id"])
        if q["schema"]!="phiequivalence.request.v1" or type(q["budget"]) is not int or not 1<=q["budget"]<=50_000 or type(q["options"]) is not dict:
            raise ValueError("unknown request schema or verification budget")
        if type(q["assumptions"]) not in (list,tuple) or len(q["assumptions"])>8:raise ValueError("invalid assumptions")
        for x in q["assumptions"]:ident(x)
        r=q["relation"]
        if not isinstance(r,str):raise ValueError("invalid relation identifier")
        a=object_of(q["source"]);b=object_of(q["target"]);pin=digest(q)
        expected_scope={"relation":r,"assumptions":q["assumptions"],"budget":q["budget"],"direction":"source_to_target","source_domain":[a.kind,a.units],"target_domain":[b.kind,b.units]}
        if c["request_sha256"]!=pin or c["id"]!="pec-"+pin[:24] or not _exact(c["scope"],expected_scope) or c["object_sha256"]!={"source":a.artifact_digest,"target":b.artifact_digest}:
            raise ValueError("object, question or scope mismatch")
        e=fields(c["evidence"],("schema","request_sha256","source_sha256","target_sha256","relation","verdict","evidence_class","verification","witness","authority"))
        if e["schema"]!="phiequivalence.result.v1" or e["authority"]!="none" or e["verification"]!="CANDIDATE" or e["relation"]!=r or e["request_sha256"]!=pin or e["source_sha256"]!=a.artifact_digest or e["target_sha256"]!=b.artifact_digest:
            raise ValueError("candidate evidence binding")
        if q["assumptions"]:
            if e["verdict"]!="UNKNOWN":raise ValueError("unverified assumption cannot support proof")
            return {"verification":"UNAVAILABLE","verdict":"UNKNOWN","authority":"none","reason":"external hypotheses not discharged"}
        v,k,w=_replay(a,b,r,q["options"],e["witness"],q["budget"])
        outcome="UNKNOWN" if v is None else "ESTABLISHED_IN_SCOPE" if v else "REFUTED_IN_SCOPE"
        if outcome!=e["verdict"]:raise ValueError("candidate conclusion differs from independent check")
        if v is None:return {"verification":"UNAVAILABLE","verdict":"UNKNOWN","authority":"none","reason":"independent replay not established"}
        if k!=e["evidence_class"] or not _exact(w,e["witness"]):raise ValueError("unverified evidence class or exact witness")
        return {"schema":"phiequivalence.replay.v1","verification":"CHECKED","verdict":outcome,"relation":r,"request_sha256":pin,"certificate_sha256":c["sha256"],"evidence_class":k,"authority":"none"}
    except (ValueError,TypeError,KeyError,IndexError,RecursionError,OverflowError) as e:
        return {"verification":"REJECTED","verdict":"UNKNOWN","authority":"none","reason":str(e)}
