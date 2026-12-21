import unittest
from phiequivalence.objects import make
from phiequivalence.invariants import agreement,similarity
class Invariances(unittest.TestCase):
    def test_similarity_and_equal_but_non_similar(self):
        a=make("matrix",[[1,0],[0,1]])
        b=make("matrix",[[1,1],[0,1]])
        self.assertTrue(all(x["agrees"] for x in agreement(a,b,["trace","determinant"])))
        self.assertFalse(similarity(a,b,[[1,0],[0,1]])["witness_valid"])
        a=make("matrix",[[2,1],[0,3]])
        b=make("matrix",[[3,0],[1,2]])
        self.assertTrue(similarity(a,b,[[0,1],[1,0]])["witness_valid"])
    def test_equal_size_not_equal_degrees(self):
        makeg=lambda e:make("graph",{"vertices":["a","b","c","d"],"edges":e,"directed":False})
        x=makeg([["a","b"],["b","c"],["c","d"]]);y=makeg([["a","b"],["a","c"],["a","d"]])
        self.assertFalse(agreement(x,y,["degree_multiset"])[0]["agrees"])
    def test_units_and_orientation(self):
        a=make("matrix",[[1]],units="meter");b=make("matrix",[[-1]],units="meter")
        self.assertFalse(agreement(a,b,["orientation_sign"])[0]["agrees"])
        with self.assertRaises(ValueError):agreement(a,make("matrix",[[1]],units="second"),["trace"])
