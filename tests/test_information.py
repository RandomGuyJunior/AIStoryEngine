import unittest,json
from story_engine.information import Information,new_information,Manifestation,Channel,Status
class InformationTests(unittest.TestCase):
    def setUp(self):
        self.i=Information(new_information())
        self.i.actor("player","forest",(0,0),"Human")
        self.i.actor("enemy","forest",(3,0),"Creature")
        self.i.actor("witness","forest",(4,0),"Witness")
        self.i.actor("distant","city",(0,0),"Merchant")
    def test_invisible_effect(self):
        self.assertEqual(self.i.emit("enemy",[]),{})
    def test_visual_obstruction(self):
        self.i.obstruct("player","enemy")
        views=self.i.emit("enemy",[Manifestation("Flash",Channel.VISUAL),Manifestation("Bang",Channel.AUDIBLE)])
        self.assertEqual(views["player"],["Bang"])
        self.assertEqual(views["witness"],["Flash","Bang"])
        self.assertNotIn("distant",views)
    def test_private_sensation(self):
        views=self.i.emit("enemy",[Manifestation("Pain",Channel.INTERNAL,recipient="player"),Manifestation("XP +10",Channel.SYSTEM,recipient="player")])
        self.assertEqual(views,{"player":["Pain"]})
    def test_range(self):
        self.assertNotIn("player",self.i.emit("enemy",[Manifestation("Tiny glow",Channel.VISUAL,2)]))
    def test_knowledge_transfer(self):
        self.i.fact("vault","unknown entity")
        self.i.learn("witness","vault","a preserved king",Status.HYPOTHESIS,"inspection")
        self.assertEqual(self.i.knowledge("enemy"),[])
        self.assertTrue(self.i.tell("witness","enemy","vault"))
        self.assertEqual(self.i.knowledge("enemy"),[{"claim":"a preserved king","status":"hypothesis"}])
        self.assertFalse(self.i.tell("enemy","distant","vault"))
        self.assertNotIn("unknown entity",json.dumps(self.i.knowledge("enemy")))
    def test_confirmed_testimony_is_rumour(self):
        self.i.fact("event","bridge collapsed")
        self.i.learn("witness","event","bridge collapsed",Status.CONFIRMED,"witnessed")
        self.i.tell("witness","enemy","event")
        self.assertEqual(self.i.knowledge("enemy")[0]["status"],"rumour")
    def test_false_confirmation_rejected(self):
        self.i.fact("event","bridge collapsed")
        with self.assertRaises(ValueError): self.i.learn("enemy","event","bridge intact",Status.CONFIRMED,"guess")
    def test_cues_filter_unseen_actors(self):
        self.i.obstruct("player","enemy")
        self.assertEqual(self.i.cues("player",{"enemy":"Approach","distant":"Travel","witness":"Wait"}),[{"actor":"witness","intention":"Wait"}])
    def test_persistence_roundtrip(self):
        self.i.emit("enemy",[Manifestation("Flash",Channel.VISUAL)])
        other=Information(json.loads(json.dumps(self.i.s)))
        self.assertEqual(other.observations("player"),self.i.observations("player"))
    def test_sound_obstruction(self):
        self.i.obstruct("enemy","player",Channel.AUDIBLE)
        self.assertNotIn("player",self.i.emit("enemy",[Manifestation("Whisper",Channel.AUDIBLE)]))
