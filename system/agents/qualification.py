import asyncio
from datetime import datetime
from core.database import db
from core.ai import ai

class QualificationAgent:
    def __init__(self):
        self.db = db
        self.ai = ai

    async def run(self, limit: int = 50):
        """Batch process researched leads (Legacy)"""
        leads = await self.db.get_leads_by_status("researched", limit=limit)
        for lead in leads:
            await self.run_one(lead["id"])

    async def run_one(self, lead_id: str):
        """Process a single lead - called by N8N"""
        lead = await self.db.get_lead_by_id(lead_id)
        if not lead:
            return {"error": "Lead not found"}

        print(f"Qualifying lead: {lead['full_name']}")
        qualification = await ai.qualify_lead(lead)
        
        tier = qualification.get("lead_tier", "tier_3_discard")
        score = qualification.get("icp_score", 0)
        reasoning = qualification.get("reasoning", "")
        
        status = "qualified" if tier != "tier_3_discard" else "disqualified"
        
        update_fields = {
            "lead_tier": tier,
            "icp_score": score,
            "qualification_reasoning": reasoning,
            "status": status,
            "updated_at": datetime.utcnow()
        }
        
        await self.db.update_lead(lead_id, update_fields)
        return {
            "lead_id": lead_id,
            "lead_tier": tier,
            "icp_score": score,
            "reasoning": reasoning
        }

qualification_agent = QualificationAgent()
