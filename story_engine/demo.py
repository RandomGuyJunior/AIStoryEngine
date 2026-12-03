"""Synthetic fixture exercising the private information boundary."""
from .core import require
from .information import Information,new_information,Manifestation,Channel
class Demo:
    def initial(self):
        info=new_information(); i=Information(info)
        i.actor("player","Rocky clearing",(0,0),"A human carrying a blade.")
        i.actor("creature","Rocky clearing",(3,0),"A scaled creature.")
        return {"player":{"hp":100,"resistance":.85},"creature":{"hp":65,"awakened":False},"information":info}
    def validate(self,s):
        require(all(type(s[a]["hp"]) is int and 0<=s[a]["hp"]<=100 for a in ("player","creature")))
    def info(self,s):
        # Upgrade legacy demo saves without altering their mechanical progression.
        if "information" not in s: s["information"]=self.initial()["information"]
        return Information(s["information"])
    def observe(self,s):
        return self.info(s).scene("player")
    def cues(self,s):
        return self.info(s).cues("player",{"creature":"Try to attack the human."} if all(s[a]["hp"]>0 for a in ("player","creature")) else {})
    def resolve(self,s,a,emit):
        require(isinstance(a,dict) and set(a)=={"actor","kind"} and a["kind"]=="attack" and a["actor"] in ("player","creature"))
        require(all(s[k]["hp"]>0 for k in ("player","creature")))
        if a["actor"]=="player": emit({"kind":"damage","source":"player","target":"creature","amount":23,"visual":"A blade strikes the creature."})
        else: emit({"kind":"damage","source":"creature","target":"player","amount":round(40*(1-s["player"]["resistance"])*(1.3 if s["creature"]["awakened"] else 1)),"visual":"Flames engulf the human."})
    def apply(self,s,e,emit):
        if e["kind"]=="damage":
            s[e["target"]]["hp"]=max(0,s[e["target"]]["hp"]-e["amount"])
            if not s[e["target"]]["hp"]: self.info(s).s["actors"][e["target"]]["appearance"]="Lies motionless."
        elif e["kind"]=="awaken": s["creature"]["awakened"]=True
        else: require(False)
    def perceive(self,s,e,before):
        info=self.info(s)
        if e["kind"]=="awaken":
            return info.emit("creature",[Manifestation("The creature's veins darken and its muscles tense.",Channel.VISUAL)]).get("player",[])
        result=info.emit(e["target"],[Manifestation(e["visual"],Channel.VISUAL)]).get("player",[])
        if not s[e["target"]]["hp"]: result+=info.emit(e["target"],[Manifestation("The target collapses.",Channel.VISUAL)]).get("player",[])
        return result
    def react(self,s,e,before,emit):
        if e["kind"]=="damage" and e["target"]=="creature" and before["creature"]["hp"]>50>=s["creature"]["hp"]>0 and not s["creature"]["awakened"]:
            emit({"kind":"awaken"})
