import unittest
from phiequivalence.reconstruction import solve,intersect_linear,finite_fiber
from phiequivalence.maps import parse,SCHEMA
class Recover(unittest.TestCase):
    def test_rank_nullity_and_no_solution(self):
        c=solve([[1,0]],[2])
        self.assertEqual((c["verdict"],c["particular"],c["kernel_basis"]),("MULTIPLE",("2","0"),(("0","1"),)))
        c=intersect_linear([([[1,0]],[2]),([[0,1]],["3/2"])])
        self.assertEqual((c["verdict"],c["particular"]),("UNIQUE",("2","3/2")))
        self.assertEqual(solve([[1],[1]],[0,1])["verdict"],"NONE")
    def test_finite_collision_and_partial(self):
        d=lambda s:{"kind":"finite_set","units":"id","shape":s}
        m=parse({"schema":SCHEMA,"kind":"table","source":d(["a","b","c"]),"target":d(["seen","absent"]),
                 "args":[["a","seen"],["b","seen"]],"total":False})
        self.assertEqual(finite_fiber(m,"seen")["fiber"],("a","b"))
        self.assertEqual(finite_fiber(m,"absent")["missing_definedness"],("c",))
        with self.assertRaises(ValueError):finite_fiber(m,"out")
    def test_shape_refusals(self):
        with self.assertRaises(ValueError):solve([[1,2],[3,4]],[1])
        with self.assertRaises(ValueError):intersect_linear([([[1]],[1]),([[1,0]],[0])])
