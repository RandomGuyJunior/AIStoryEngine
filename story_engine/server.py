"""Private single-user MCP server. Do not expose on an unauthenticated public URL."""
import os
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from .core import Store
from .demo import Demo

path=Path(os.environ.get("STORY_DB","saves/story.sqlite"))
path.parent.mkdir(parents=True,exist_ok=True)
store=Store(path,{"demo":Demo()})
mcp=FastMCP("AI Story Engine",host="127.0.0.1",port=8787,stateless_http=True,json_response=True,
    instructions="You are an observer, not the mechanical authority. Call tools before definitive mechanical narration. Never invent outcomes or hidden explanations. Only narrate returned observations. This server currently supports a synthetic demonstration only.")
@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def list_systems()->dict:
    """List playable systems. Demo is illustrative, not canonical."""
    return {"systems":[{"id":"demo","name":"Observer boundary demonstration"}]}
@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False,destructiveHint=False,idempotentHint=False))
def start_campaign(system:str)->dict:
    """Create a campaign when the player explicitly requests one."""
    if system not in store.systems: return {"ok":False,"message":"System unavailable"}
    return {"campaign":store.create(system)}
@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def observe_scene(campaign:str)->dict:
    """Read only perceivable scene facts and behaviour cues."""
    try: return store.view(campaign)
    except Exception: return {"ok":False,"message":"Campaign unavailable"}
@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False,destructiveHint=False,idempotentHint=True))
def submit_action(campaign:str,request_id:str,version:int,actor:str,kind:str)->dict:
    """Submit an attempted action, never an outcome. Reuse request ID only for retries. Demo supports attack."""
    return store.submit(campaign,request_id,version,{"actor":actor,"kind":kind})
if __name__=="__main__":
    mcp.run(transport="streamable-http")
