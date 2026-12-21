import unittest
from phiequivalence.adapters import export_polynomial,fixture_polynomial
from phiequivalence.objects import make
class OfflineAdapters(unittest.TestCase):
    def test_projection_has_no_authority(self):
        q=fixture_polynomial()
        self.assertEqual(q["source"]["schema"],"philemma.source.v1")
        self.assertEqual(q["authority"],"none")
        self.assertNotEqual(q["source_sha256"],fixture_polynomial(False)["source_sha256"])
    def test_wrong_fragment(self):
        a=make("vector",[1])
        with self.assertRaises(ValueError):export_polynomial(a,a)
