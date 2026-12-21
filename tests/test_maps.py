import unittest
from phiequivalence.maps import parse,SCHEMA,verify_inverse,linear_roots_cancel
def finite(xs):return {"kind":"finite_set","units":"u","shape":xs}
def vec(n,units="u"):return {"kind":"vector","units":units,"shape":n}
def make(f,t,kind,args,total=True):return parse({"schema":SCHEMA,"kind":kind,"source":f,"target":t,"args":args,"total":total})
class Maps(unittest.TestCase):
    def test_finite_total_inverse(self):
        m=make(finite(["a","b"]),finite(["c","d"]),"table",[["a","c"],["b","d"]])
        self.assertTrue(verify_inverse(m,m.inverse()))
        self.assertEqual(m.inverse().image("d"),"b")
        with self.assertRaises(ValueError):make(finite(["a","b"]),finite(["c"]),"table",[["a","c"]])
        p=make(finite(["a","b"]),finite(["c"]),"table",[["a","c"]],False)
        with self.assertRaises(ValueError):p.image("b")
        with self.assertRaises(ValueError):p.inverse()
    def test_affine_exact(self):
        v=make(vec(2),vec(2),"affine",{"matrix":[[2,1],[1,1]],"offset":[2,"3/2"]})
        self.assertTrue(verify_inverse(v,v.inverse()))
        self.assertEqual(v.inverse().image(v.image(["1/4","-2"])),("1/4","-2"))
        with self.assertRaises(ValueError):
            make(vec(2),vec(1),"affine",{"matrix":[[1,0]],"offset":[0]}).inverse()
        with self.assertRaises(ValueError):
            make(vec(2),vec(2),"affine",{"matrix":[[1,1],[1,1]],"offset":[0,0]}).inverse()
    def test_rewrite_keeps_pole(self):
        z=linear_roots_cancel([1,2],[1])
        self.assertEqual(z["numerator_roots"],("2",))
        self.assertEqual(z["denominator_roots"],())
        self.assertEqual(z["excluded_points"],("1",))
