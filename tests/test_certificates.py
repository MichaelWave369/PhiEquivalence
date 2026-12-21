import copy
import unittest
from phiequivalence.certificates import issue
from phiequivalence.verify import verify
from phiequivalence.objects import make
from phiequivalence.relations import REQUEST
from phiequivalence.wire import digest
def request(rel,a,b,opt=None):
    return {"schema":REQUEST,"id":"run","relation":rel,"source":a.wire(),"target":b.wire(),"options":opt or {},"budget":200,"assumptions":[]}
def reseal(p):p["sha256"]=digest({k:v for k,v in p.items() if k!="sha256"});return p
class Certificates(unittest.TestCase):
    def test_replay_and_resealed_witness_tampering(self):
        a,b=make("rational","1/2"),make("rational","2/4",source="other")
        q=request("exact_value",a,b)
        p=issue(q)
        self.assertEqual(p,issue(q))
        self.assertEqual(verify(p)["verification"],"CHECKED")
        for key in ("scope","object_sha256","checker","formal_reference","evidence","authority"):
            x=copy.deepcopy(p)
            x[key]={"invented":"changed"}
            self.assertEqual(verify(reseal(x))["verification"],"REJECTED")
        x=copy.deepcopy(p);x["evidence"]["witness"]["same_declared_value"]=False
        self.assertEqual(verify(reseal(x))["verification"],"REJECTED")
    def test_graph_witness_negative_and_independent_invariants(self):
        f=lambda edges:make("graph",{"vertices":["a","b","c","d"],"directed":False,"edges":edges})
        a=f([["a","b"],["b","c"],["c","d"]]);b=f([["a","c"],["c","d"],["d","b"]])
        c=f([["a","b"],["a","c"],["a","d"]])
        for b0 in (b,c):
            self.assertEqual(verify(issue(request("graph_isomorphism",a,b0)))["verification"],"CHECKED")
        q=request("invariant_agreement",make("matrix",[[1,0],[0,2]]),make("matrix",[[2,0],[0,1]]),
                  {"names":["trace","rank","determinant","orientation_sign"]})
        self.assertEqual(verify(issue(q))["verification"],"CHECKED")
    def test_unknown_has_no_receipt_promotion(self):
        q=request("open_ended",make("integer",1),make("integer",2))
        self.assertEqual(verify(issue(q))["verification"],"UNAVAILABLE")
        q["assumptions"]=["outside_fragment"]
        self.assertEqual(verify(issue(q))["verdict"],"UNKNOWN")
