import os
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

class Database:
    def __init__(self):
        url: str = os.getenv("SUPABASE_URL", "")
        key: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
        if not url or not key:
            print("Warning: SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY not found in environment.")
        self.supabase: Optional[Client] = create_client(url, key) if url and key else None

    async def get_leads_by_status(self, status: str, limit: Optional[int] = None, order_by: Optional[str] = None) -> List[Dict[Any, Any]]:
        client = self.supabase
        if not client:
            return []
        query = client.table("leads").select("*").eq("status", status)
        if order_by:
            # Assuming format "column DESC" or "column"
            parts = order_by.split()
            col = parts[0]
            desc = len(parts) > 1 and parts[1].upper() == "DESC"
            query = query.order(col, desc=desc)
        if limit:
            query = query.limit(limit)
        
        result = query.execute()
        return result.data

    async def get_lead_by_linkedin_url(self, url: str) -> Optional[Dict[Any, Any]]:
        client = self.supabase
        if not client: return None
        result = client.table("leads").select("*").eq("linkedin_profile", url).execute()
        return result.data[0] if result.data else None

    async def get_lead_by_provider_id(self, provider_id: str) -> Optional[Dict[Any, Any]]:
        client = self.supabase
        if not client: return None
        result = client.table("leads").select("*").eq("linkedin_provider_id", provider_id).execute()
        return result.data[0] if result.data else None

    async def insert_lead(self, data: Dict[str, Any]) -> Optional[Dict[Any, Any]]:
        client = self.supabase
        if not client: return None
        result = client.table("leads").insert(data).execute()
        return result.data[0] if result.data else None

    async def update_lead(self, lead_id: str, data: Dict[str, Any]) -> Optional[Dict[Any, Any]]:
        client = self.supabase
        if not client: return None
        result = client.table("leads").update(data).eq("id", lead_id).execute()
        return result.data[0] if result.data else None

    async def log_action(self, lead_id: str, action: str, payload: Dict[str, Any], source: str = "system") -> Optional[Dict[Any, Any]]:
        client = self.supabase
        if not client: return None
        log_data = {
            "lead_id": lead_id,
            "action": action,
            "payload": payload,
            "source": source
        }
        result = client.table("outreach_log").insert(log_data).execute()
        return result.data[0] if result.data else None

    async def get_today_quota(self) -> Dict[str, int]:
        client = self.supabase
        if not client: return {"connections_sent": 0, "dms_sent": 0, "comments_posted": 0}
        today = datetime.utcnow().date().isoformat()
        result = client.table("daily_outreach_quota").select("*").eq("date", today).execute()
        if not result.data:
            # Initialize for today
            init_data = {"date": today, "connections_sent": 0, "dms_sent": 0, "comments_posted": 0}
            res = client.table("daily_outreach_quota").insert(init_data).execute()
            return res.data[0] if res.data else init_data
        return result.data[0]

    async def increment_daily_quota(self, field: str):
        client = self.supabase
        if not client: return
        today = datetime.utcnow().date().isoformat()
        quota = await self.get_today_quota()
        new_value = quota.get(field, 0) + 1
        client.table("daily_outreach_quota").update({field: new_value}).eq("date", today).execute()

    async def get_leads_needing_followup(self, days_since_dm: int = 5) -> List[Dict[Any, Any]]:
        client = self.supabase
        if not client: return []
        cutoff = (datetime.utcnow() - timedelta(days=days_since_dm)).isoformat()
        result = client.table("leads") \
            .select("*") \
            .eq("status", "dm_sent") \
            .eq("replied", False) \
            .lt("first_message_sent_at", cutoff) \
            .execute()
        return result.data

db = Database()
