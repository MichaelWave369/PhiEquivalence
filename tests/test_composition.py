import unittest
from phiequivalence.composition import Path,commutes
from phiequivalence.maps import parse,SCHEMA
def m(v,w,k,a,total=True):
    return parse({"schema":SCHEMA,"kind":k,"source":v,"target":w,"args":a,"total":total})
def v(n,u="u"):return {"kind":"vector","shape":n,"units":u}
def s(*a):return {"kind":"finite_set","shape":a,"units":"id"}
class Compose(unittest.TestCase):
    def test_associativity_and_noncommutation(self):
        f=Path((m(v(2),v(2),"affine",{"matrix":[[1,1],[0,1]],"offset":[0,0]}),))
        g=Path((m(v(2),v(2),"affine",{"matrix":[[2,0],[0,1]],"offset":[0,0]}),))
        h=Path((m(v(2),v(2),"identity",None),))
        self.assertTrue(commutes(f.compose(g).compose(h),f.compose(g.compose(h)))["commutes"])
        self.assertFalse(commutes(f.compose(g),g.compose(f))["commutes"])
        with self.assertRaises(ValueError):f.compose(Path((m(v(2,"seconds"),v(2,"seconds"),"identity",None),)))
    def test_partial_domains_and_losses(self):
        a=Path((m(s("a","b"),s("x"),"table",[("a","x")],False),m(s("x"),s("x"),"identity",None)))
        b=Path((m(s("a","b"),s("x"),"table",[("a","x"),("b","x")]),))
        self.assertFalse(a.report()["total_on_declared_source"])
        self.assertTrue(a.report()["loss_not_assumed_repaired"])
        self.assertEqual(commutes(a,b)["counterexample"],"b")
        self.assertTrue(commutes(a,a)["commutes"])
