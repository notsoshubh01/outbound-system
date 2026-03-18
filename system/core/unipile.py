import os
import httpx
from dotenv import load_dotenv
from typing import Optional, Dict, Any, List
import re

load_dotenv()

class UnipileWrapper:
    def __init__(self):
        self.api_key = os.getenv("UNIPILE_API_KEY")
        self.base_url = "https://api.unipile.com/api/v1"
        self.headers = {
            "X-API-KEY": self.api_key,
            "accept": "application/json"
        }

    def extract_handle(self, url: str) -> Optional[str]:
        """Extracts LinkedIn handle from profile URL."""
        if not url: return None
        # Pattern for https://www.linkedin.com/in/handle/
        match = re.search(r"linkedin\.com/in/([^/?#]+)", url)
        if match:
            return match.group(1).strip("/")
        return None

    async def _get(self, endpoint: str) -> Dict[str, Any]:
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(f"{self.base_url}/{endpoint}", headers=self.headers)
                if response.status_code != 200:
                    print(f"Unipile API Error {response.status_code}: {response.text}")
                    return {}
                return response.json()
            except Exception as e:
                print(f"Unipile Connection Error: {e}")
                return {}

    async def get_profile_by_handle(self, handle: str) -> Dict[str, Any]:
        """GET /api/v1/users/{handle}"""
        return await self._get(f"users/{handle}")

    async def get_positions(self, handle: str) -> List[Dict[str, Any]]:
        """GET /api/v1/users/{handle}/positions"""
        result = await self._get(f"users/{handle}/positions")
        return result.get("items", []) if isinstance(result, dict) else []

    async def get_education(self, handle: str) -> List[Dict[Any, Any]]:
        """GET /api/v1/users/{handle}/education"""
        result = await self._get(f"users/{handle}/education")
        return result.get("items", []) if isinstance(result, dict) else []

    async def get_user_posts(self, handle: str, limit: int = 10):
        # Specific endpoint for posts might vary in Unipile API
        return await self._get(f"users/{handle}/posts?limit={limit}")

    async def like_post(self, post_id: str):
        # Placeholder for liking a post
        return {"status": "liked"}

    async def send_connection_request(self, provider_id: str, message: Optional[str] = None):
        # Placeholder for connection request POST
        return {"status": "sent"}

    async def send_message(self, provider_id: str, message: str):
        # Placeholder for message POST
        return {"status": "sent"}

unipile = UnipileWrapper()
