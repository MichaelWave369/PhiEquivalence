import unittest
from phiequivalence.pockets import Mesh,Pocket,combine
class Pockets(unittest.TestCase):
    def test_glue_and_conflict(self):
        a=combine([("one",(("x","1"),("y","2"))),("two",(("x","1"),("z","3")))])
        self.assertEqual(a["assignments"],(("x","1"),("y","2"),("z","3")))
        self.assertEqual(combine([("x",(("a","1"),)),("y",(("a","2"),))])["status"],"CONFLICT")
    def test_invalidation_and_scope(self):
        m=Mesh([Pocket("a",None,(("x","1"),)),Pocket("b","a",(("y","2"),),("s",)),Pocket("c","a",(("z","3"),),("s",)),Pocket("s",None,(("u","4"),)),Pocket("separate",None,())])
        self.assertEqual(m.lca("b","c"),"a")
        self.assertEqual(m.route("b","c"),"LATERAL")
        a=m.compare("a")
        self.assertEqual(a["scope"],("a","b","c","s"))
        self.assertTrue(m.compare("a")["cache_hit"])
        m.compare("separate")
        self.assertEqual(m.update("s",(("u","5"),)),("a","b","c","s"))
        b=m.compare("a");c=m.compare("a",use_cache=False)
        self.assertEqual(b["result"],c["result"])
        self.assertNotEqual(a["scope_sha256"],b["scope_sha256"])
        self.assertTrue(m.compare("separate")["cache_hit"])
    def test_cycle_and_work_bound(self):
        with self.assertRaises(ValueError):Mesh([Pocket("a",None,(),("b",)),Pocket("b","a",(),("a",))])
        m=Mesh([Pocket("a",None,()),Pocket("b","a",())])
        with self.assertRaises(ValueError):m.compare("a",budget=1)
