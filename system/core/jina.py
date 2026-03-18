import os
import httpx
from dotenv import load_dotenv
from typing import Dict, Any, List

load_dotenv()

class JinaWrapper:
    def __init__(self):
        self.api_key = os.getenv("JINA_API_KEY")
        self.headers = {
            "Authorization": f"Bearer {self.api_key}" if self.api_key else "",
            "X-Return-Format": "markdown"
        }

    async def search(self, query: str) -> str:
        """Search the web using Jina Search."""
        url = f"https://s.jina.ai/{query}"
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, headers=self.headers)
                if response.status_code != 200:
                    print(f"Jina Search Error {response.status_code}: {response.text}")
                    return ""
                return response.text
            except Exception as e:
                print(f"Jina Connection Error: {e}")
                return ""

    async def read(self, target_url: str) -> str:
        """Read a webpage using Jina Reader."""
        url = f"https://r.jina.ai/{target_url}"
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, headers=self.headers)
                if response.status_code != 200:
                    print(f"Jina Reader Error {response.status_code}: {response.text}")
                    return ""
                return response.text
            except Exception as e:
                print(f"Jina Connection Error: {e}")
                return ""

jina = JinaWrapper()
