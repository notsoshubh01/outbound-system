import os
from apify_client import ApifyClient
from dotenv import load_dotenv

load_dotenv()

class ApifyWrapper:
    def __init__(self):
        token = os.getenv("APIFY_API_TOKEN")
        self.actor_uid = os.getenv("APIFY_ACTOR_UID")
        self.client = ApifyClient(token) if token else None

    async def run_leads_finder(self, search_url: str, limit: int = 50):
        """Runs the leads-finder actor with the provided search URL."""
        if not self.client or not self.actor_uid:
            print("Error: Apify client or actor UID not configured.")
            return []

        # Prepare actor input
        # Note: Input structure depends on the specific actor. 
        # For 'code_crafter/leads-finder', we assume it takes a search URL.
        run_input = {
            "searchUrl": search_url,
            "limitPerInit": limit
        }

        # Run the actor and wait for it to finish
        print(f"Running Apify actor {self.actor_uid} for URL: {search_url}")
        run = self.client.actor(self.actor_uid).call(run_input=run_input)

        # Fetch and return actor results from the run's dataset
        results = []
        for item in self.client.dataset(run["defaultDatasetId"]).iterate_items():
            results.append(item)
        
        return results

apify = ApifyWrapper()
