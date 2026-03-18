import asyncio
import json
from datetime import datetime
from core.database import db
from core.unipile import unipile
from core.jina import jina
from core.ai import ai
from core.rate_limiter import human_delay

class ResearchAgent:
    def __init__(self):
        self.db = db
        self.unipile = unipile
        self.jina = jina
        self.ai = ai

    async def run(self, limit: int = 20):
        """Batch process enriched leads (Legacy)"""
        leads = await self.db.get_leads_by_status("enriched", limit=limit)
        count = 0
        for lead in leads:
            await self.run_one(lead["id"])
            count += 1
            await asyncio.sleep(5)
        return count

    async def run_one(self, lead_id: str):
        """Process a single lead - called by N8N"""
        lead = await self.db.get_lead_by_id(lead_id)
        if not lead:
            return {"error": "Lead not found"}

        print(f"Researching lead: {lead['full_name']}")
        provider_id = lead.get("linkedin_provider_id")
        
        # Part A: LinkedIn Posts
        posts = []
        if provider_id:
            posts_data = await self.unipile.get_posts(provider_id)
            posts = posts_data.get("items", [])[:10]

        # Part B: Web Research via Jina
        search_query = f"{lead['full_name']} {lead.get('company_name', '')} news 2025"
        web_results = await jina.search(search_query)

        # Part C: AI Synthesis
        research_data = await ai.extract_research_insights(lead, posts, web_results)
        
        # Update Lead
        update_fields = {
            "post_summary": research_data.get("post_summary"),
            "personalization_points": research_data.get("personalization_points"),
            "web_research_summary": research_data.get("web_research_summary"),
            "linkedin_post_id_comment": research_data.get("best_post_id"),
            "status": "researched",
            "updated_at": datetime.utcnow()
        }
        
        await self.db.update_lead(lead_id, update_fields)
        return {"lead_id": lead_id, "research": research_data}

research_agent = ResearchAgent()
