"""Unsigned, scope-bound PEC candidate issuance. No verification authority."""
from .wire import canonical,loads,digest
from .relations import evaluate,request

SCHEMA="phiequivalence.pec.v1"
CHECKER="phiequivalence.independent.v1"
def issue(payload):
    q,a,b=request(payload)
    q=loads(canonical(q))
    r=evaluate(q)
    body={"schema":SCHEMA,"id":"pec-"+digest(q)[:24],"checker":CHECKER,"request":q,
          "request_sha256":digest(q),"object_sha256":{"source":a.artifact_digest,"target":b.artifact_digest},
          "scope":{"relation":q["relation"],"assumptions":q["assumptions"],"budget":q["budget"],
                   "direction":"source_to_target","source_domain":[a.kind,a.units],"target_domain":[b.kind,b.units]},
          "evidence":r,"formal_reference":None,"authority":"none"}
    body=loads(canonical(body))
    return {**body,"sha256":digest(body)}
