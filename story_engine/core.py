"""Private, transactional simulation. No model-facing raw state API."""
import json, sqlite3, secrets
from contextlib import contextmanager

class Rejected(Exception): pass

def require(condition):
    if not condition: raise Rejected()

def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True)

class Store:
    def __init__(self, path, systems):
        self.path, self.systems = path, systems
        with self.db() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS campaigns(id TEXT PRIMARY KEY, system TEXT NOT NULL, version INTEGER NOT NULL, state TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS receipts(campaign TEXT, request TEXT, fingerprint TEXT NOT NULL, result TEXT NOT NULL, PRIMARY KEY(campaign,request));
            CREATE TABLE IF NOT EXISTS events(campaign TEXT, version INTEGER, data TEXT NOT NULL, PRIMARY KEY(campaign,version));
            """)
    @contextmanager
    def db(self):
        db=sqlite3.connect(self.path,timeout=10)
        try:
            with db: yield db
        finally: db.close()
    def create(self, system):
        rules=self.systems[system]
        state=rules.initial()
        rules.validate(state)
        cid=secrets.token_urlsafe(24)
        with self.db() as db:
            db.execute("INSERT INTO campaigns VALUES(?,?,0,?)",(cid,system,encode(state)))
        return cid
    def load(self, db, cid):
        row=db.execute("SELECT system,version,state FROM campaigns WHERE id=?",(cid,)).fetchone()
        require(row is not None)
        return self.systems[row[0]],row[1],json.loads(row[2])
    def view(self,cid):
        with self.db() as db:
            rules,v,s=self.load(db,cid)
            return {"version":v,"scene":rules.observe(s),"cues":rules.cues(s)}
    def submit(self,cid,request,version,action):
        try:
            require(type(version) is int and isinstance(request,str) and 0<len(request)<=128)
            fingerprint=encode([version,action])
            with self.db() as db:
                db.execute("BEGIN IMMEDIATE")
                rules,v,s=self.load(db,cid)
                old=db.execute("SELECT fingerprint,result FROM receipts WHERE campaign=? AND request=?",(cid,request)).fetchone()
                if old:
                    require(old[0]==fingerprint)
                    return json.loads(old[1])
                require(v==version)
                queue=[]; observations=[]
                rules.resolve(s,action,queue.append)
                for i,event in enumerate(queue):
                    require(i<256)
                    before=json.loads(encode(s))
                    rules.apply(s,event,queue.append)
                    observations.extend(rules.perceive(s,event,before))
                    rules.react(s,event,before,queue.append)
                rules.validate(s)
                result={"ok":True,"version":v+1,"observations":observations}
                db.execute("UPDATE campaigns SET version=?,state=? WHERE id=?",(v+1,encode(s),cid))
                db.execute("INSERT INTO events VALUES(?,?,?)",(cid,v+1,encode(queue)))
                db.execute("INSERT INTO receipts VALUES(?,?,?,?)",(cid,request,fingerprint,encode(result)))
                return result
        except Exception:
            return {"ok":False,"message":"Action could not be resolved. Observe again or ask the player."}
