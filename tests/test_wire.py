import unittest
from phiequivalence.wire import canonical,digest,loads

class WireTests(unittest.TestCase):
    def test_roundtrip_and_integrity(self):
        a={"β":[1,False,"1/2"],"a":-2}
        self.assertEqual(loads(canonical(a)),a)
        self.assertEqual(digest(a),digest(dict(reversed(list(a.items())))))
    def test_malformed(self):
        for x in (b'{"x":1,"x":2}',b'1.0',b'NaN',b'Infinity',b'-0',b'"\\ud800"',b'['*1000+b']'*1000):
            with self.subTest(data=x[:20]),self.assertRaises(ValueError):loads(x)
