"""Frozen 27-family exact, adversarial and bounded scope exercise."""
from dataclasses import asdict
from itertools import product
from random import Random
from fractions import Fraction
from .wire import digest,loads,canonical
from .objects import make,read,encode
from .maps import parse,verify_inverse,linear_roots_cancel,SCHEMA
from .invariants import agreement,similarity
from .relations import evaluate,quotient,REQUEST
from .composition import Path,commutes
from .reconstruction import solve,intersect_linear
from .pockets import Pocket,Mesh,combine
from .observation import pair,partition,minimal_distinguishing
from .certificates import issue
from .verify import verify
PROTOCOL="phiequivalence.protocol.v1"
SEED=369
BUDGET=200
LABELS=[
"Canonical rationals","Artifact identity vs value","Ambiguous encoding refusal","Finite bijection",
"Inverse / singularity","Excluded poles","Trace and determinant","Incomplete invariants","Units and orientation",
"Finite quotient","Structural isomorphism","Nontransitive tolerance","Unique linear fiber","Ambiguous linear fiber",
"Inconsistency","Typed associativity","Commuting diagram","Loss after projection","Compatible local gluing",
"Warm versus full recompute","Recursion cycle","Observer refinement","Empty vs missing observers","Distinguishing subset",
"Deterministic PEC replay","Resealed tamper","Unsupported obligation"
]
def req(rel,a,b,options=None,budget=BUDGET):
    return {"schema":REQUEST,"id":"lab","relation":rel,"source":a.wire(),"target":b.wire(),"budget":budget,
            "assumptions":[],"options":options or {}}
def shape(k,s):return {"kind":k,"units":"unitless","shape":s}
def map_(k,a,b,args,total=True):return parse({"schema":SCHEMA,"kind":k,"source":a,"target":b,"args":args,"total":total})
def obs(i):return {"id":f"coordinate-{i}","kind":"coordinate","index":i}
def g(e,vs=("a","b","c","d")):return make("graph",{"vertices":vs,"edges":e,"directed":False})
def refuse(v):
    try:v()
    except ValueError:return True
    return False

def report():
    rows=[]
    def add(finding,ok,scope="EXACT_FIXTURE"):
        k=len(rows)
        if not ok:raise AssertionError(LABELS[k])
        rows.append({"id":f"E{k+1:02}","label":LABELS[k],"classification":scope,"outcome":"PASS","evidence":finding})
    rng=Random(SEED)
    values=[(rng.randrange(-40,40),rng.randrange(1,30)) for _ in range(18)]
    outs=[read(encode(make("rational",f"{n}/{d}" if n else "0"))).value for n,d in values]
    add({"values":outs,"source_pairs":values},outs==[str(Fraction(n,d)) for n,d in values])
    a=make("rational","2/4",source="alpha");b=make("rational","1/2",source="beta")
    add({"same_value":a.same_value(b),"same_artifact":a.artifact_digest==b.artifact_digest},a.same_value(b) and a.artifact_digest!=b.artifact_digest)
    bad=[b'{"a":1,"a":2}',b'-0',b'1.0',b'NaN'];rejected=sum(refuse(lambda:loads(x)) for x in bad)
    add({"refused":rejected},rejected==4)
    x=shape("finite_set",["a","b"]);y=shape("finite_set",["c","d"])
    f=map_("table",x,y,[["a","c"],["b","d"]]);add(f.witness(),verify_inverse(f,f.inverse()))
    s=shape("vector",2)
    M=map_("affine",s,s,{"matrix":[[2,1],[1,1]],"offset":[0,0]})
    Z=map_("affine",s,s,{"matrix":[[1,1],[1,1]],"offset":[0,0]})
    add({"inverse":M.inverse().wire(),"singular_refused":refuse(Z.inverse)},verify_inverse(M,M.inverse()) and refuse(Z.inverse))
    w=linear_roots_cancel([1,2],[1]);add(w,w["excluded_points"]==("1",) and not w["denominator_roots"])
    a=make("matrix",[[2,1],[0,3]]);b=make("matrix",[[3,0],[1,2]])
    w=similarity(a,b,[[0,1],[1,0]]);add(w,w["witness_valid"] and all(x["agrees"] for x in w["invariants"]))
    i=make("matrix",[[1,0],[0,1]]);n=make("matrix",[[1,1],[0,1]])
    a=agreement(i,n,["trace","determinant"]);add({"agreements":a,"different_from_identity":not i.same_value(n)},all(x["agrees"] for x in a) and not i.same_value(n))
    a=make("matrix",[[1]],units="meter");b=make("matrix",[[-1]],units="meter")
    w=agreement(a,b,["orientation_sign"]);add({"signs":w,"units_refused":refuse(lambda:agreement(a,make("matrix",[[1]],units="second"),["trace"]))},not w[0]["agrees"])
    w=quotient(["a","b","c"],[("a","a"),("a","b"),("b","a"),("b","b"),("c","c")]);add(w,w["classes"]==(("a","b"),("c",)))
    a=g([["a","b"],["b","c"],["c","d"]]);b=g([["a","c"],["c","d"],["d","b"]]);c=g([["a","b"],["a","c"],["a","d"]])
    good=evaluate(req("graph_isomorphism",a,b));bad=evaluate(req("graph_isomorphism",a,c));unknown=evaluate(req("graph_isomorphism",a,b,budget=1))
    add({"established":good,"refuted":bad,"bounded":unknown},[good["verdict"],bad["verdict"],unknown["verdict"]]==["ESTABLISHED_IN_SCOPE","REFUTED_IN_SCOPE","UNKNOWN"],"BOUNDED_FINITE")
    points=[make("rational",z) for z in ("0","3/4","3/2")];labels="abc"
    pairs=[(labels[i],labels[j]) for i,j in product(range(3),repeat=2) if evaluate(req("approximate",points[i],points[j],{"tolerance":"1"}))["verdict"]=="ESTABLISHED_IN_SCOPE"]
    w=quotient(list(labels),pairs);add(w,w["status"]=="REFUSED")
    a=intersect_linear([([[1,0]],[2]),([[0,1]],["3/2"])]);add(a,a["verdict"]=="UNIQUE" and a["particular"]==("2","3/2"))
    a=solve([[1,0]],[2]);add(a,a["verdict"]=="MULTIPLE" and a["kernel_basis"]==(("0","1"),))
    a=solve([[1],[1]],[0,1]);add(a,a["verdict"]=="NONE")
    p=Path((M,));q=Path((map_("affine",s,s,{"matrix":[[2,0],[0,1]],"offset":[0,0]}),));r=Path((map_("identity",s,s,None),))
    w=commutes(p.compose(q).compose(r),p.compose(q.compose(r)));add(w,w["commutes"] is True)
    w=commutes(p.compose(q),q.compose(p));add(w,w["commutes"] is False)
    u=Path((map_("affine",s,shape("vector",1),{"matrix":[[1,0]],"offset":[0]}),
      map_("affine",shape("vector",1),shape("vector",1),{"matrix":[[2]],"offset":[0]})))
    w=u.report();add(w,w["loss_not_assumed_repaired"])
    a=combine([("p",(("x","1"),)),("q",(("x","1"),("y","2")))])
    b=combine([("p",(("x","1"),)),("q",(("x","2"),))])
    add({"compatible":a,"conflict":b},a["status"]=="UNIQUE_ON_UNION" and b["status"]=="CONFLICT")
    m=Mesh([Pocket("root",None,(("a","1"),)),Pocket("child","root",(("b","2"),),("shared",)),Pocket("shared",None,(("c","3"),))])
    full=m.compare("root");warm=m.compare("root");m.update("shared",(("c","4"),));next_=m.compare("root");flat=m.compare("root",use_cache=False)
    add({"cold":full,"warm":warm,"updated":next_,"fresh":flat},full["result"]==warm["result"] and next_["result"]==flat["result"],"BOUNDED_FINITE")
    a=refuse(lambda:Mesh([Pocket("left",None,(),("right",)),Pocket("right",None,(),("left",))]));add({"refused_cycle":a},a)
    a,b,c=[make("vector",z,identity=k) for k,z in zip("abc",([1,2],[1,3],[5,3]))]
    coarse=partition([a,b,c],[obs(0)]);fine=partition([a,b,c],[obs(0),obs(1)])
    add({"coarse":coarse,"refined":fine},len(coarse["classes"])==2 and len(fine["classes"])==3)
    a0,a1=pair(a,b,{"observers":[]}),pair(a,b,{"observers":[obs(3)]})
    add({"empty":a0,"missing":a1},a0[0] is True and a1[0] is None)
    w=minimal_distinguishing([a,b,c],[obs(0),obs(1)])
    h=make("recurrence",{"index":-2,"state":[1,1],"label":"signed-fixture"})
    j=make("recurrence",{"index":8,"state":[1,9],"label":"signed-fixture"})
    same,rw=pair(h,j,{"observers":[{"id":"first","kind":"recurrence_state","index":0}]})
    add({"minimum":w,"recurrence_fixture":rw},len(w["observer_ids"])==2 and same and not h.same_value(j))
    q=req("exact_value",make("rational","2/4"),make("rational","1/2",source="other"));cert=issue(q);done=verify(cert)
    add({"replay":done,"pec":cert},cert==issue(q) and done["verification"]=="CHECKED")
    corrupt=loads(canonical(cert));corrupt["evidence"]["witness"]["same_declared_value"]=False
    corrupt["sha256"]=digest({k:v for k,v in corrupt.items() if k!="sha256"});out=verify(corrupt)
    add(out,out["verification"]=="REJECTED")
    w=verify(issue(req("unrestricted_equivalence",make("integer",1),make("integer",1))))
    add(w,w["verification"]=="UNAVAILABLE","UNKNOWN_RETAINED")
    out={"schema":PROTOCOL,"seed":SEED,"graph_search_cap":BUDGET,"classification":"REPLAYED_EXACT_FIXTURES",
         "authority":"none","families":rows,"open_conjectures":"NOT_ATTEMPTED"}
    return {**out,"sha256":digest(out)}

if __name__=="__main__":
    import sys
    sys.stdout.buffer.write(canonical(report())+b"\n")
