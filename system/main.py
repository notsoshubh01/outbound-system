import os
from datetime import datetime
from fastapi import FastAPI, BackgroundTasks, Header, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from core.database import db

app = FastAPI(title="Outbound Agent API")

INTERNAL_SECRET = os.getenv("INTERNAL_API_SECRET", "change-me")

def verify(x_internal_secret: str = Header(...)):
    if x_internal_secret != INTERNAL_SECRET:
        raise HTTPException(status_code=401, detail="Unauthorized")

# ── Health ────────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok", "timestamp": datetime.utcnow()}

# ── Models ───────────────────────────────────────────────────────────────────

class LeadRequest(BaseModel):
    lead_id: str

class ProspectRequest(BaseModel):
    search_url: str
    dataset_name: str
    limit: int = 50

# ── Agent endpoints (called by N8N HTTP Request nodes) ────────────────────────

@app.post("/run/prospect")
async def run_prospect(req: ProspectRequest, background_tasks: BackgroundTasks, _=Depends(verify)):
    """N8N calls this when Find Prospects is clicked or Monday cron fires."""
    from agents.prospecting import prospecting_agent
    background_tasks.add_task(prospecting_agent.run, req.search_url, req.limit)
    return {"status": "started", "dataset_name": req.dataset_name}

@app.post("/run/enrich")
async def run_enrich(req: LeadRequest, _=Depends(verify)):
    """N8N calls this per lead inside a Loop Over Items node."""
    from agents.enrichment import enrichment_agent
    result = await enrichment_agent.run_one(req.lead_id)
    return result

@app.post("/run/research")
async def run_research(req: LeadRequest, _=Depends(verify)):
    from agents.research import research_agent
    result = await research_agent.run_one(req.lead_id)
    return result

@app.post("/run/qualify")
async def run_qualify(req: LeadRequest, _=Depends(verify)):
    from agents.qualification import qualification_agent
    result = await qualification_agent.run_one(req.lead_id)
    return result

@app.post("/run/send-connection")
async def run_send_connection(req: LeadRequest, _=Depends(verify)):
    from agents.outreach import outreach_agent
    result = await outreach_agent.run_one(req.lead_id)
    return result

@app.post("/run/write-dm")
async def run_write_dm(req: LeadRequest, _=Depends(verify)):
    from agents.writing import writing_agent
    result = await writing_agent.run_one(req.lead_id)
    return result

@app.post("/run/followup")
async def run_followup(req: LeadRequest, _=Depends(verify)):
    from agents.followup import followup_agent
    result = await followup_agent.run_one(req.lead_id)
    return result

@app.post("/analyze/reply")
async def analyze_reply(payload: dict, authenticated: bool = Depends(verify)):
    """Analyze an incoming message for sentiment and intent"""
    message_text = payload.get("text")
    lead_id = payload.get("lead_id")
    
    if not message_text:
        return {"error": "No message text"}
        
    analysis = await ai.analyze_sentiment(message_text)
    
    if lead_id:
        await db.update_lead(lead_id, {
            "last_reply_sentiment": analysis.get("sentiment"),
            "status": "replied"
        })
        await db.log_action(lead_id, "reply_received", {"text": message_text, "analysis": analysis})
        
    return {"analysis": analysis}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
