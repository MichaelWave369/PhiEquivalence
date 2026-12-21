import itertools
import unittest
from phiequivalence.objects import make
from phiequivalence.relations import evaluate,quotient,REQUEST
def req(r,a,b,opt=None,budget=200):
    return {"schema":REQUEST,"id":"rq","relation":r,"source":a.wire(),"target":b.wire(),"options":opt or {},"budget":budget,"assumptions":[]}
def graph(e,d=False):
    return make("graph",{"vertices":["a","b","c","d"],"edges":e,"directed":d})
class Relations(unittest.TestCase):
    def test_scope_and_witness(self):
        a=graph([["a","b"],["b","c"],["c","d"]])
        b=graph([["d","c"],["c","b"],["b","a"]])
        c=graph([["a","b"],["a","c"],["a","d"]])
        self.assertEqual(evaluate(req("graph_isomorphism",a,b))["verdict"],"ESTABLISHED_IN_SCOPE")
        self.assertEqual(evaluate(req("graph_isomorphism",a,c))["verdict"],"REFUTED_IN_SCOPE")
        self.assertEqual(evaluate(req("graph_isomorphism",a,b,budget=1))["verdict"],"UNKNOWN")
        z=evaluate({**req("exact_value",a,a),"assumptions":["unverified"]})
        self.assertEqual(z["verdict"],"UNKNOWN")
        self.assertEqual(z["authority"],"none")
    def test_nontransitive_nearness(self):
        points=["a","b","c"]
        vals=[make("rational",x) for x in ["0","3/4","3/2"]]
        pairs=[]
        for i,j in itertools.product(range(3),repeat=2):
            r=evaluate(req("approximate",vals[i],vals[j],{"tolerance":"1"}))
            if r["verdict"]=="ESTABLISHED_IN_SCOPE":pairs.append((points[i],points[j]))
        self.assertEqual(quotient(points,pairs)["counterexample"][0],"not_transitive")
        self.assertEqual(len(quotient(points,[(x,x) for x in points])["classes"]),3)
