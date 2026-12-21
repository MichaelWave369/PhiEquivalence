import unittest
from phiequivalence.objects import make,read,encode
class Objects(unittest.TestCase):
    def test_exact_roundtrip_provenance_domains(self):
        for a,b in [("2/4","1/2"),("-9/12","-3/4"),("0/7","0")]:
            x=make("rational",a,source="originA")
            y=make("rational",b,source="originB")
            self.assertEqual(read(encode(x)),x)
            self.assertTrue(x.same_value(y))
            self.assertNotEqual(x.artifact_digest,y.artifact_digest)
        i=make("integer",2)
        self.assertFalse(i.same_value(make("rational","2")))
        self.assertTrue(i.cast_q().same_value(make("rational","2")))
    def test_normalize_polynomial_and_graph(self):
        p=make("polynomial",{"variables":["x","y"],"terms":[[[1,0],"1/3"],[[1,0],"2/3"],[[0,1],"0"]]})
        self.assertEqual(p.value,(("x","y"),(((1,0),"1"),)))
        g=make("graph",{"vertices":["b","a"],"edges":[["b","a"]],"directed":False})
        self.assertEqual(read(encode(g)),g)
    def test_refusals(self):
        for k,v in [("rational","-0"),("rational","1/0"),("rational","0.5"),("rational",True),("matrix",[[1],[1,2]]),
                    ("finite_set",["a","a"]),("graph",{"vertices":["a"],"edges":[["a","a"]],"directed":False})]:
            with self.assertRaises(ValueError):make(k,v)
