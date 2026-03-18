import asyncio
from datetime import datetime
from core.database import db
from core.unipile import unipile
from core.rate_limiter import human_delay

MAX_DAILY_CONNECTIONS = 30

class OutreachAgent:
    def __init__(self):
        self.db = db
        self.unipile = unipile

    async def run(self):
        """Legacy batch runner"""
        leads = await self.db.get_leads_by_status("qualified")
        for lead in leads:
            await self.run_one(lead["id"])

    async def run_one(self, lead_id: str):
        """Process a single lead - called by N8N"""
        lead = await self.db.get_lead_by_id(lead_id)
        if not lead:
            return {"error": "Lead not found"}

        provider_id = lead.get("linkedin_provider_id")
        post_id = lead.get("linkedin_post_id_comment")
        
        if not provider_id:
            return {"error": "Missing provider_id"}

        # 1. Like a post if available
        if post_id:
            print(f"Liking post {post_id} for {lead['full_name']}")
            await self.unipile.like_post(post_id)
            await human_delay(30, 60)

        # 2. Send Connection Request
        print(f"Sending connection request to: {lead['full_name']}")
        res = await self.unipile.send_connection_request(provider_id)
        
        if res.get("status") in ["sent", "success"]:
            # Status update will be done by N8N after this returns success
            return {"lead_id": lead_id, "success": True}
        
        return {"lead_id": lead_id, "success": False, "error": res.get("message")}

outreach_agent = OutreachAgent()
