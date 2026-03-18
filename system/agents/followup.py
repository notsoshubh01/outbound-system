import asyncio
from datetime import datetime
from core.database import db
from core.unipile import unipile

class FollowupAgent:
    def __init__(self):
        self.db = db
        self.unipile = unipile

    async def run(self):
        """Legacy batch runner"""
        leads = await self.db.get_leads_needing_followup(days_since_dm=5)
        for lead in leads:
            await self.run_one(lead["id"])

    async def run_one(self, lead_id: str):
        """Process a single lead - called by N8N after 5-day wait"""
        lead = await self.db.get_lead_by_id(lead_id)
        if not lead:
            return {"error": "Lead not found"}

        # Generate simple follow-up
        followup_text = f"Hi {lead['first_name']}, just checking if you saw my previous message. Would love to stay in touch!"
        provider_id = lead.get("linkedin_provider_id")

        if provider_id:
            print(f"Sending follow-up to {lead['full_name']}")
            await self.unipile.send_message(provider_id, followup_text)
            
        return {"lead_id": lead_id, "followup_text": followup_text}

followup_agent = FollowupAgent()
 village
