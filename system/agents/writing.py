import asyncio
from datetime import datetime
from core.database import db
from core.unipile import unipile
from core.ai import ai

class WritingAgent:
    def __init__(self):
        self.db = db
        self.unipile = unipile
        self.ai = ai

    async def run(self):
        """Legacy batch runner"""
        leads = await self.db.get_leads_by_status("qualified")
        for lead in leads:
            await self.run_one(lead["id"])

    async def run_one(self, lead_id: str):
        """Process a single lead - called by N8N (after connection accepted)"""
        lead = await self.db.get_lead_by_id(lead_id)
        if not lead:
            return {"error": "Lead not found"}

        print(f"Writing DM for: {lead['full_name']}")
        copy = await ai.generate_copy(lead)
        
        dm_text = copy.get("dm_1")
        touchpoint = lead.get("personalization_points", "").split(",")[0] if lead.get("personalization_points") else ""

        # Send DM via Unipile
        provider_id = lead.get("linkedin_provider_id")
        if provider_id and dm_text:
            print(f"Sending DM to {lead['full_name']}")
            await self.unipile.send_message(provider_id, dm_text)
            
        return {
            "lead_id": lead_id,
            "dm_text": dm_text,
            "personalization_touchpoint": touchpoint
        }

writing_agent = WritingAgent()
