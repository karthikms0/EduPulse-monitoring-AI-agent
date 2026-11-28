"""SQLite episodic memory and persistent Q-learning policy."""
import json, math, sqlite3
from .models import AdvisoryResult

class StudentEpisodicMemory:
    def __init__(self, db_path="edupulse_memory.db"):
        self.db_path=db_path; self._init_db()
    def _connect(self): return sqlite3.connect(self.db_path)
    def _init_db(self):
        with self._connect() as c:
            c.execute("""CREATE TABLE IF NOT EXISTS advisories (episode_id TEXT PRIMARY KEY,timestamp TEXT,student_id TEXT,student_name TEXT,risk_level TEXT,risk_score REAL,action_taken TEXT,escalated INTEGER,reward REAL,feature_vector TEXT)""")
            c.execute("""CREATE TABLE IF NOT EXISTS q_table (state_key TEXT,action_name TEXT,q_value REAL,visits INTEGER DEFAULT 0,PRIMARY KEY(state_key,action_name))""")
    def save_advisory(self,rec,vec):
        with self._connect() as c: c.execute("INSERT OR REPLACE INTO advisories VALUES (?,?,?,?,?,?,?,?,?,?)",(rec.episode_id,rec.timestamp,rec.student_id,rec.student_name,rec.risk_level,rec.risk_score,rec.action_taken,int(rec.escalated),rec.reward,json.dumps(vec)))
    def recall_similar(self,vec,top_k=3):
        with self._connect() as c: rows=c.execute("SELECT episode_id,risk_level,action_taken,reward,feature_vector FROM advisories").fetchall()
        out=[]
        for r in rows:
            v=json.loads(r[4]); dot=sum(a*b for a,b in zip(vec,v)); na=math.sqrt(sum(a*a for a in vec)); nb=math.sqrt(sum(b*b for b in v)); sim=dot/(na*nb) if na and nb else 0
            if sim>=.85: out.append({"episode_id":r[0],"risk_level":r[1],"action_taken":r[2],"reward":r[3],"similarity":round(sim,3)})
        return sorted(out,key=lambda x:x["similarity"],reverse=True)[:top_k]
    def get_state_q(self,state,actions):
        with self._connect() as c: rows=c.execute("SELECT action_name,q_value FROM q_table WHERE state_key=?",(state,)).fetchall()
        q={r[0]:float(r[1]) for r in rows}; return {a:q.get(a,0.0) for a in actions}
    def update_q(self,state,action,reward,alpha=.35,gamma=0.0,next_state=None,actions=None):
        with self._connect() as c:
            row=c.execute("SELECT q_value,visits FROM q_table WHERE state_key=? AND action_name=?",(state,action)).fetchone(); old=float(row[0]) if row else 0; visits=int(row[1]) if row else 0
            future=max(self.get_state_q(next_state,actions).values()) if next_state and actions else 0
            new=round(old+alpha*(reward+gamma*future-old),4); c.execute("INSERT OR REPLACE INTO q_table VALUES (?,?,?,?)",(state,action,new,visits+1))
        return new
    def get_full_q_table(self):
        with self._connect() as c: rows=c.execute("SELECT state_key,action_name,q_value FROM q_table").fetchall()
        out={}
        for s,a,q in rows: out.setdefault(s,{})[a]=round(q,3)
        return out
    def save_q_table(self,path):
        with open(path,"w",encoding="utf-8") as f: json.dump(self.get_full_q_table(),f,indent=2)
    def load_q_table(self,path):
        with open(path,encoding="utf-8") as f: table=json.load(f)
        with self._connect() as c:
            for state,actions in table.items():
                for action,value in actions.items(): c.execute("INSERT OR REPLACE INTO q_table(state_key,action_name,q_value,visits) VALUES(?,?,?,COALESCE((SELECT visits FROM q_table WHERE state_key=? AND action_name=?),0))",(state,action,float(value),state,action))
    def reset_q_table(self):
        with self._connect() as c: c.execute("DELETE FROM q_table")
    def list_recent(self,limit=15):
        with self._connect() as c: rows=c.execute("SELECT episode_id,timestamp,student_id,student_name,risk_level,risk_score,action_taken,escalated,reward FROM advisories ORDER BY timestamp DESC LIMIT ?",(limit,)).fetchall()
        keys=("episode_id","timestamp","student_id","student_name","risk_level","risk_score","action_taken","escalated","reward")
        return [dict(zip(keys,r)) for r in rows]
