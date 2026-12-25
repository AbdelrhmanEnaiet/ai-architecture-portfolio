"""Regression checks for v2. The original ten checks stay in their own file."""
import unittest
from nerdawy import setup, answer, stock

class Regressions(unittest.TestCase):
    def setUp(self):
        self.db=setup()
        self.addCleanup(self.db.close)
    def ask(self,q,user="demo"):
        return answer(self.db,q,user)
    # 1. An explicit new title never falls back to the previous one.
    def test_unknown_title_is_not_replaced(self):
        self.ask("Red Rising in Nasr City?")
        state,msg=self.ask("What about Foundation in Nasr City?")
        self.assertEqual(state,"NOTFOUND")
        self.assertNotIn("Red Rising",msg)
    def test_area_follow_up_keeps_title(self):
        self.ask("Red Rising in Nasr City?")
        state,msg=self.ask("طب الجيزة؟")
        self.assertEqual(state,"STALE")
        self.assertIn("Red Rising",msg)
    # 2. A price limit is a hard limit. Red Rising costs 350 EGP in Nasr City.
    def test_price_limit(self):
        self.assertEqual(self.ask("Red Rising in Nasr City under 100 EGP?")[0],"OVERLIMIT")
        self.assertEqual(self.ask("Red Rising in Nasr City under 350 EGP?")[0],"OVERLIMIT")
        self.assertEqual(self.ask("Red Rising in Nasr City at most 350 EGP?")[0],"REPORTED")
        self.assertEqual(self.ask("Red Rising في مدينة نصر أقل من ١٠٠ جنيه")[0],"OVERLIMIT")
    def test_unknown_price_cannot_satisfy_limit(self):
        self.db.execute("UPDATE inventory SET price=NULL WHERE title='Red Rising' AND branch='Nasr City'")
        self.assertEqual(self.ask("Red Rising in Nasr City under 900 EGP?")[0],"OVERLIMIT")
    def test_corrected_limit_keeps_other_constraints(self):
        first=self.ask("Something like Red Rising in Nasr City under 500 EGP")[1]
        self.assertIn("Dune",first)
        second=self.ask("Actually, make it 300 EGP")[1]
        self.assertIn("The Hunger Games",second)
        self.assertIn("Nasr City",second)
        self.assertIn("Left out: Dune",second)
    # 3. Paraphrases reach the same search.
    def test_paraphrase(self):
        a=self.ask("Can I get something like Red Rising in Nasr City?")
        b=self.ask("Similar to Red Rising in Nasr City?")
        self.assertEqual(a,b)
        self.assertIn("Dune",a[1])
    def test_polite_like_is_not_discovery(self):
        self.assertEqual(self.ask("I'd like Red Rising in Nasr City")[0],"REPORTED")
    # 4. The real request status is shown, and only to its owner.
    def test_request_status(self):
        for status in ("REJECTED","CONFIRMED"):
            self.db.execute("UPDATE requests SET status=? WHERE reference='R17'",(status,))
            self.assertEqual(self.ask("R17")[0],status)
            self.assertNotIn("waiting",self.ask("R17")[1].lower())
        self.assertEqual(self.ask("R17","guest")[1].replace("R17",""),self.ask("R99","guest")[1].replace("R99",""))
    def test_one_second_past_the_limit(self):
        self.assertEqual(stock(1,1,5+1/60),"STALE")
        self.assertEqual(stock(2,1,1440+1/60),"STALE")
        self.assertEqual(stock(1,1,None),"UNKNOWN")
    def test_outage_keeps_recommendation(self):
        from nerdawy import respond
        r=respond(self.db,"Something like Red Rising in Nasr City",outage=True)
        self.assertEqual(r["state"],"OUTAGE")
        self.assertIn("Dune",r["text"])
        self.assertNotIn("EGP",r["text"])
        self.assertNotIn("reported",r["text"])
