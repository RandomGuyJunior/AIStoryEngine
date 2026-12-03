import unittest,tempfile,json
from pathlib import Path
from story_engine.core import Store
from story_engine.demo import Demo
class CoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"test.sqlite"
        self.store=Store(self.path,{"demo":Demo()})
        self.cid=self.store.create("demo")
    def tearDown(self): self.tmp.cleanup()
    def attack(self,r="a",v=0,actor="player"):
        return self.store.submit(self.cid,r,v,{"actor":actor,"kind":"attack"})
    def test_trigger_and_retry(self):
        a=self.attack()
        self.assertTrue(a["ok"])
        self.assertIn("veins darken",str(a))
        self.assertEqual(self.attack(),a)
        self.assertNotIn("veins darken",str(self.attack("b",1)))
    def test_restart(self):
        a=self.attack()
        self.store=Store(self.path,{"demo":Demo()})
        self.assertEqual(self.attack(),a)
        self.assertEqual(self.store.view(self.cid)["version"],1)
    def test_no_secrets(self):
        text=json.dumps([self.store.view(self.cid),self.attack()])
        for secret in ("resistance","awakened","amount","hp","0.85"):
            self.assertNotIn(secret,text)
    def test_reject_injection(self):
        self.assertFalse(self.store.submit(self.cid,"x",0,{"actor":"player","kind":"attack","amount":1000})["ok"])
        self.assertEqual(self.store.view(self.cid)["version"],0)
    def test_stale(self):
        self.attack()
        self.assertFalse(self.attack("b")["ok"])
    def test_rollback(self):
        class Broken(Demo):
            def react(self,*args): raise RuntimeError("SECRET")
        self.store.systems["demo"]=Broken()
        r=self.attack()
        self.assertFalse(r["ok"])
        self.assertNotIn("SECRET",str(r))
        self.assertEqual(self.store.view(self.cid)["version"],0)
if __name__=="__main__": unittest.main()
