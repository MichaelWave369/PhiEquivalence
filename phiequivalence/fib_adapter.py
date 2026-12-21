"""Translate one pinned Fibfinity counterexample envelope into exact scalar evidence."""
import re
from .objects import fields,array,make,rat,qstr
from .wire import digest
from .certificates import issue
from .verify import verify
FIB_REV="32f34994b5d45f6fdb311466b1225ae5ca7e985e"

def inspect_fixture(body,revision):
    if revision!=FIB_REV:raise ValueError("unrecognized producer revision")
    b=fields(body,("schema","authority","kind","source","target","assumptions","preserved_at_1_1","lost_at_2_2","map","inverse","proof_reference","status"))
    if (b["schema"],b["authority"],b["kind"],b["status"])!=("fibfinity369.equivalence-obligation.v1","none","observational","REFUTED_AS_UNRESTRICTED_VALUE_IDENTITY"):
        raise ValueError("unsupported envelope")
    if any(b[k] is not None for k in ("map","inverse","proof_reference")) or b["assumptions"]!=["bounded lattice samples","point evaluation"] or b["preserved_at_1_1"] is not True:
        raise ValueError("unsupported scope, witness, or authority")
    for k in ("source","target"):
        if not isinstance(b[k],str) or not re.fullmatch("[a-f0-9]{64}",b[k]):raise ValueError("invalid observation integrity reference")
    l,r=array(b["lost_at_2_2"],2,2)
    l,r=qstr(rat(l)),qstr(rat(r))
    if l==r:raise ValueError("claimed contrast missing")
    a=make("rational",l,identity="left-point-2-2",source="Fibfinity369")
    z=make("rational",r,identity="right-point-2-2",source="Fibfinity369")
    q={"schema":"phiequivalence.request.v1","id":"fib-point-2-2","relation":"exact_value",
       "source":a.wire(),"target":z.wire(),"options":{},"budget":1,"assumptions":[]}
    return {"scope":"exact scalar contrast at (2,2), not global interchangeability","producer_revision":revision,
            "source_envelope_sha256":digest(body),"earlier_agreement_is_reported_not_replayed":True,
            "authority":"none","receipt":verify(issue(q))}

if __name__=="__main__":
    from .wire import loads,canonical,MAX_BYTES
    import sys
    x=loads(sys.stdin.buffer.read(MAX_BYTES+1))
    sys.stdout.buffer.write(canonical(inspect_fixture(x,FIB_REV))+b"\n")
