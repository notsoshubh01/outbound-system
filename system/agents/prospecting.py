import asyncio
from core.database import db
from core.apify import apify
from datetime import datetime

class ProspectingAgent:
    def __init__(self):
        self.db = db
        self.apify = apify

    async def run(self, search_url: str, dataset_name: str = "default_run", limit: int = 50):
        """
        Runs the prospecting flow:
        1. Trigger Apify actor to find leads.
        2. Deduplicate results against existing leads.
        3. Insert new leads into Supabase with status 'raw'.
        """
        print(f"[{datetime.utcnow()}] Prospecting Agent started: {dataset_name}")
        
        # 1. Run Apify Actor
        results = await self.apify.run_leads_finder(search_url, limit)
        print(f"Found {len(results)} potential leads from Apify.")

        new_leads_count = 0
        for item in results:
            linkedin_profile = item.get("linkedin_profile") or item.get("url")
            if not linkedin_profile:
                continue

            # 2. Deduplicate
            existing = await self.db.get_lead_by_linkedin_url(linkedin_profile)
            if existing:
                print(f"Skipping existing lead: {linkedin_profile}")
                continue

            # 3. Map Apify data to local schema
            # Adjust mapping based on actual Apify actor output
            lead_data = {
                "first_name": item.get("firstName"),
                "last_name": item.get("lastName"),
                "full_name": item.get("fullName") or f"{item.get('firstName', '')} {item.get('lastName', '')}".strip(),
                "linkedin_profile": linkedin_profile,
                "company_name": item.get("companyName"),
                "company_website": item.get("companyWebsite"),
                "headline": item.get("headline"),
                "status": "raw",
                "dataset_name": dataset_name
            }

            # Insert lead
            await self.db.insert_lead(lead_data)
            new_leads_count += 1
            print(f"Inserted new lead: {lead_data['full_name']} ({linkedin_profile})")

        print(f"Prospecting Agent finished. Inserted {new_leads_count} new leads.")
        return new_leads_count

prospecting_agent = ProspectingAgent()
