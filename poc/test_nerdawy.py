import unittest
from nerdawy import setup, answer, stock

class Demo(unittest.TestCase):
    def setUp(self):
        self.db=setup()
        self.addCleanup(self.db.close)
    def ask(self,q,user="demo"):
        return answer(self.db,q,user)
    def test_fresh(self):
        self.assertEqual(self.ask("Red Rising in Nasr City?")[0],"REPORTED")
    def test_stale_followup(self):
        self.ask("Red Rising")
        state,msg=self.ask("طب الجيزة؟")
        self.assertEqual(state,"STALE")
        self.assertNotIn("3",msg)
    def test_daily(self):
        self.assertEqual(self.ask("ريد رايزنج في الدقي")[0],"DAILY")
        self.assertEqual(self.ask("Dune in Giza")[0],"STALE")
    def test_manual(self):
        self.assertEqual(self.ask("Red Rising في المعادي")[0],"CALL")
    def test_combined(self):
        state,msg=self.ask("Similar to Red Rising in Nasr City?")
        self.assertEqual(state,"ZERO")
        self.assertIn("Dune",msg)
    def test_abstain(self):
        self.assertEqual(self.ask("Recommend similar to The Hobbit")[0],"ABSTAIN")
    def test_boundaries(self):
        for tier,limit in [(1,5),(2,1440)]:
            self.assertIn(stock(tier,1,limit),("REPORTED","DAILY"))
            self.assertEqual(stock(tier,1,limit+1),"STALE")
            self.assertEqual(stock(tier,1,-1),"UNKNOWN")
    def test_pending(self):
        self.assertEqual(self.ask("حالة R17")[0],"PENDING")
        self.assertEqual(self.ask("R17","guest")[0],"UNKNOWN")
    def test_no_writes_to_holds(self):
        self.assertEqual(self.ask("احجز Red Rising")[0],"HANDOFF")
        self.assertEqual(self.db.execute("SELECT * FROM requests").fetchall(),[("R17","demo","PENDING")])
    def test_session(self):
        self.ask("Dune")
        self.assertEqual(self.ask("طب الجيزة؟","guest")[0],"CLARIFY")
