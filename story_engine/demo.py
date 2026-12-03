"""Synthetic fixture only; not a canonical magic system."""
from .core import require
class Demo:
    def initial(self):
        return {"player":{"hp":100,"resistance":.85},"creature":{"hp":65,"awakened":False}}
    def validate(self,s):
        require(all(type(s[a]["hp"]) is int and 0<=s[a]["hp"]<=100 for a in ("player","creature")))
    def observe(self,s):
        return {"location":"Rocky clearing","people":[{"actor":a,"appearance":("Standing" if s[a]["hp"]>0 else "Motionless")} for a in ("player","creature")]}
    def cues(self,s):
        return [{"actor":"creature","intention":"Try to attack the human."}] if all(s[a]["hp"]>0 for a in ("player","creature")) else []
    def resolve(self,s,a,emit):
        require(isinstance(a,dict) and set(a)=={"actor","kind"} and a["kind"]=="attack" and a["actor"] in ("player","creature"))
        require(all(s[k]["hp"]>0 for k in ("player","creature")))
        if a["actor"]=="player": emit({"kind":"damage","target":"creature","amount":23,"visual":"A blade strikes the creature."})
        else: emit({"kind":"damage","target":"player","amount":round(40*(1-s["player"]["resistance"])*(1.3 if s["creature"]["awakened"] else 1)),"visual":"Flames engulf the human."})
    def apply(self,s,e,emit):
        if e["kind"]=="damage": s[e["target"]]["hp"]=max(0,s[e["target"]]["hp"]-e["amount"])
        elif e["kind"]=="awaken": s["creature"]["awakened"]=True
        else: require(False)
    def perceive(self,s,e,before):
        if e["kind"]=="awaken": return ["The creature's veins darken and its muscles tense."]
        return [e["visual"]]+(["The target collapses."] if not s[e["target"]]["hp"] else [])
    def react(self,s,e,before,emit):
        if e["kind"]=="damage" and e["target"]=="creature" and before["creature"]["hp"]>50>=s["creature"]["hp"]>0 and not s["creature"]["awakened"]:
            emit({"kind":"awaken"})
