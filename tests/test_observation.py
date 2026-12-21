import unittest
from phiequivalence.objects import make
from phiequivalence.observation import pair,partition,minimal_distinguishing
def s(name,i):return {"id":name,"kind":"coordinate","index":i}
class Observation(unittest.TestCase):
    def test_refinement_and_scope(self):
        a=make("vector",[1,2],identity="a");b=make("vector",[1,3],identity="b");c=make("vector",[5,3],identity="c")
        self.assertEqual(partition([a,b,c],[s("x",0)])["classes"],(("a","b"),("c",)))
        self.assertEqual(partition([a,b,c],[s("x",0),s("y",1)])["classes"],(("a",),("b",),("c",)))
        self.assertEqual(minimal_distinguishing([a,b,c],[s("x",0),s("y",1)])["observer_ids"],("x","y"))
        self.assertEqual(minimal_distinguishing([a,b,c],[s("x",0)],1)["verdict"],"UNKNOWN")
    def test_empty_missing_and_different(self):
        a=make("vector",[3],identity="a");b=make("vector",[4],identity="b")
        v,w=pair(a,b,{"observers":[]});self.assertTrue(v);self.assertTrue(w["vacuous"])
        v,w=pair(a,b,{"observers":[s("missing",1)]});self.assertIsNone(v)
        v,w=pair(a,b,{"observers":[s("x",0),s("missing",1)]});self.assertFalse(v)
    def test_recurrence_state_observed_not_whole_identity(self):
        a=make("recurrence",{"index":-2,"state":[1,1],"label":"fib"},identity="a")
        b=make("recurrence",{"index":8,"state":[1,9],"label":"fib"},identity="b")
        self.assertTrue(pair(a,b,{"observers":[{"id":"first","kind":"recurrence_state","index":0}]})[0])
        self.assertFalse(a.same_value(b))
