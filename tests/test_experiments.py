import unittest
from phiequivalence.experiments import report
from phiequivalence.wire import digest
class ExperimentCampaign(unittest.TestCase):
    def test_protocol_replay(self):
        a=report()
        self.assertEqual(a,report())
        self.assertEqual(len(a["families"]),27)
        self.assertEqual(a["families"][-1]["evidence"]["verification"],"UNAVAILABLE")
        self.assertEqual(a["sha256"],digest({k:v for k,v in a.items() if k!="sha256"}))
