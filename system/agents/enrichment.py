import asyncio
from datetime import datetime
from typing import List, Dict, Any
from core.database import db
from core.unipile import unipile
from core.rate_limiter import human_delay

class EnrichmentAgent:
    def __init__(self):
        self.db = db
        self.unipile = unipile

    async def run(self, limit: int = 50):
        """Batch process raw leads (Legacy / Backup)"""
        print(f"[{datetime.utcnow()}] Enrichment Agent started (batch mode).")
        leads = await self.db.get_leads_by_status("raw", limit=limit)
        
        enriched_count = 0
        for lead in leads:
            result = await self.run_one(lead["id"])
            if "error" not in result:
                enriched_count += 1
            await asyncio.sleep(2)

        print(f"Enrichment Agent finished. Enriched {enriched_count} leads.")
        return enriched_count

    async def run_one(self, lead_id: str):
        """Process a single lead - called by N8N"""
        lead = await self.db.get_lead_by_id(lead_id)
        if not lead:
            return {"error": "Lead not found"}

        url = lead.get("linkedin_profile")
        if not url:
            return {"error": "No LinkedIn profile URL"}

        handle = self.unipile.extract_handle(url)
        profile = await self.unipile.get_profile_by_handle(handle)
        if not profile:
            return {"error": "Failed to fetch profile from Unipile"}

        # Map Unipile data to enrichment fields
        enrichment_data = {
            "linkedin_provider_id": profile.get("provider_id"),
            "public_id": profile.get("public_id"),
            "headline": profile.get("headline"),
            "linkedin_bio": profile.get("summary"),
            "current_company_role": self._extract_role(profile.get("positions", []), current=True),
            "last_company_role": self._extract_role(profile.get("positions", []), current=False),
            "education": ", ".join([e.get("school_name", "") for e in profile.get("education", []) if e.get("school_name")]),
            "is_premium": profile.get("is_premium", False),
            "hiring": profile.get("is_hiring", False),
            "recommendations": str(profile.get("recommendations_count", 0)),
            "status": "enriched",
            "updated_at": datetime.utcnow()
        }

        await self.db.update_lead(lead_id, enrichment_data)
        await self.db.log_action(lead_id, "enriched", {"handle": handle})
        return {"lead_id": lead_id, "enrichment": enrichment_data}

    def _extract_role(self, positions: List[Dict[str, Any]], current: bool = True) -> str:
        if not positions:
            return ""
        if current:
            pos = positions[0]
        else:
            pos = positions[1] if len(positions) > 1 else None
        
        if not pos:
            return ""
        
        title = pos.get("title", "")
        company = pos.get("company_name", "") or pos.get("company", "")
        return f"{title} at {company}".strip(" at ")

enrichment_agent = EnrichmentAgent()
