"""Trusted information projection. Never serialize private simulation state to a narrator."""
from dataclasses import dataclass
from enum import StrEnum
from math import dist, isfinite
from copy import deepcopy

class Channel(StrEnum):
    VISUAL="visual"
    AUDIBLE="audible"
    INTERNAL="internal"
    SYSTEM="system"

class Status(StrEnum):
    CONFIRMED="confirmed"
    BELIEF="belief"
    RUMOUR="rumour"
    HYPOTHESIS="hypothesis"

@dataclass(frozen=True)
class Manifestation:
    text: str
    channel: Channel
    radius: float = 20
    recipient: str | None = None
    def __post_init__(self):
        if not isinstance(self.channel,Channel) or not isinstance(self.text,str) or not self.text.strip() or len(self.text)>300 or not isfinite(self.radius) or self.radius<0:
            raise ValueError("Invalid manifestation")
        if self.channel in (Channel.INTERNAL,Channel.SYSTEM) and not self.recipient:
            raise ValueError("Private sensation requires recipient")

def new_information():
    return {"actors":{}, "facts":{}, "ledger":{}, "blocked_sight":[], "blocked_sound":[], "observations":{}, "sequence":0}

class Information:
    """All inputs to this class are trusted engine inputs, NOT raw MCP arguments."""
    def __init__(self,state):
        self.s=state
    def actor(self,actor,location,position,appearance,*,senses=("visual","audible"),visual_range=20,audible_range=20):
        if actor in self.s["actors"]: raise ValueError("Duplicate actor")
        self.s["actors"][actor]={"location":location,"position":list(position),"appearance":appearance,"senses":list(senses),"visual_range":visual_range,"audible_range":audible_range}
        self.s["ledger"][actor]={}
        self.s["observations"][actor]=[]
    def move(self,actor,location,position):
        a=self.s["actors"][actor]; a.update(location=location,position=list(position))
    def obstruct(self,a,b,channel=Channel.VISUAL):
        if channel not in (Channel.VISUAL,Channel.AUDIBLE): raise ValueError("Invalid obstruction")
        key="blocked_sight" if channel==Channel.VISUAL else "blocked_sound"
        pair=sorted([a,b])
        if pair not in self.s[key]: self.s[key].append(pair)
    def perceives(self,observer,source,manifestation):
        a=self.s["actors"][observer]; b=self.s["actors"][source]
        if manifestation.channel==Channel.SYSTEM: return False # player UI only, never narrator
        if manifestation.channel==Channel.INTERNAL: return observer==manifestation.recipient
        if manifestation.recipient is not None and observer!=manifestation.recipient: return False
        channel=manifestation.channel.value
        if channel not in a["senses"] or a["location"]!=b["location"]: return False
        blocked="blocked_sight" if channel=="visual" else "blocked_sound"
        if sorted([observer,source]) in self.s[blocked]: return False
        return dist(a["position"],b["position"])<=min(manifestation.radius,a[channel+"_range"])
    def emit(self,source,manifestations):
        """Return per-observer sensory text. Empty manifestations are invisible."""
        self.s["sequence"]+=1
        seq=self.s["sequence"]; result={}
        for observer in self.s["actors"]:
            visible=[m.text for m in manifestations if self.perceives(observer,source,m)]
            if visible:
                result[observer]=visible
                self.s["observations"][observer].append({"sequence":seq,"text":visible})
        return result
    def fact(self,key,objective):
        if key in self.s["facts"]: raise ValueError("Fact already registered")
        self.s["facts"][key]=objective
    def learn(self,actor,key,claim,status,source):
        """Only trusted systems may establish knowledge from witnessed events or verified sources."""
        if key not in self.s["facts"]: raise ValueError("Unknown fact")
        if not isinstance(status,Status): raise ValueError("Invalid knowledge status")
        if status==Status.CONFIRMED and claim!=self.s["facts"][key]: raise ValueError("Cannot confirm false claim")
        self.s["sequence"]+=1
        entries=self.s["ledger"][actor].setdefault(key,[])
        entries.append({"claim":claim,"status":status.value,"source":source,"sequence":self.s["sequence"]})
    def tell(self,speaker,listener,key):
        """Transfer only what the speaker knows and the listener can hear; never promote testimony to confirmed truth."""
        entries=self.s["ledger"][speaker].get(key,[])
        if not entries or not self.perceives(listener,speaker,Manifestation("Speech",Channel.AUDIBLE)): return False
        entry=entries[-1]
        status=Status.RUMOUR if entry["status"] in ("confirmed","rumour") else Status(entry["status"])
        self.learn(listener,key,entry["claim"],status,"testimony:"+speaker)
        return True
    def knowledge(self,actor):
        """Actor-specific beliefs, not objective facts or another actor's ledger."""
        return [{"claim":entries[-1]["claim"],"status":entries[-1]["status"]} for entries in self.s["ledger"][actor].values() if entries]
    def scene(self,observer):
        visible=[]
        for actor,a in self.s["actors"].items():
            if actor==observer or self.perceives(observer,actor,Manifestation("Presence",Channel.VISUAL)):
                visible.append({"actor":actor,"appearance":a["appearance"]})
        return {"location":self.s["actors"][observer]["location"],"people":visible}
    def cues(self,observer,intentions):
        """Only observable actors and pre-authored behavioral intentions, never mechanical rationale."""
        visible={a["actor"] for a in self.scene(observer)["people"]}
        return [{"actor":actor,"intention":text} for actor,text in intentions.items() if actor in visible and actor!=observer]
    def observations(self,observer,after=0):
        return deepcopy([e for e in self.s["observations"][observer] if e["sequence"]>after])
