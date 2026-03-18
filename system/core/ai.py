import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from typing import Dict, Any, List, Optional

load_dotenv()

class AIWrapper:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        self.client = OpenAI(api_key=api_key) if api_key else None

    async def _query(self, system_prompt: str, user_prompt: str, response_format: Optional[str] = None) -> str:
        if not self.client:
            return ""
        
        args = {
            "model": "gpt-4o",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        }
        
        if response_format == "json":
            args["response_format"] = {"type": "json_object"}

        response = self.client.chat.completions.create(**args)
        return response.choices[0].message.content

    async def summarize_posts(self, posts: List[Dict[str, Any]], prospect_context: str) -> Dict[str, Any]:
        system_prompt = """
You are a research analyst preparing a LinkedIn outreach brief.
Analyze the provided recent LinkedIn posts and extract themes, communication style, and personalization hooks.
Return JSON format.
"""
        user_prompt = f"""
Prospect Context: {prospect_context}
Posts: {json.dumps(posts)}

Extract:
1. Main themes they post about (2-3 topics)
2. Their communication style (formal/casual/thought-leader/practitioner)
3. Any specific opinions, frustrations, or insights they've expressed
4. Best personalisation hook — one specific thing from their posts that could open a conversation naturally
5. Best post ID to like before sending connection request (most recent relevant post)

Return JSON:
{{
  "post_themes": ["theme1", "theme2"],
  "communication_style": "description",
  "key_opinions": ["opinion1", "opinion2"],
  "personalization_hook": "specific hook",
  "best_post_id": "post_id"
}}
"""
        result = await self._query(system_prompt, user_prompt, response_format="json")
        try:
            return json.loads(result)
        except:
            return {}

    async def extract_research(self, web_results: str, company_info: str) -> str:
        system_prompt = "You are a research analyst. Summarize relevant signals or personalization hooks from web research and company info."
        user_prompt = f"Web Results: {web_results}\n\nCompany Info: {company_info}"
        return await self._query(system_prompt, user_prompt)

    async def generate_copy(self, prospect_data: Dict[str, Any]) -> Dict[str, str]:
        system_prompt = """
You are a expert LinkedIn copywriter. Write a 1-sentence connection request and a short, casual follow-up DM.
Rules:
- Connection request: Max 280 characters. Mention something recent from their posts or profile. No 'I would like to connect'. Use a low-friction opening.
- DM 1: Casual, relevant to the connection. Short (2-3 sentences).
"""
        user_prompt = f"Prospect Data: {json.dumps(prospect_data)}\n\nReturn JSON with 'connection_message' and 'dm_1'."
        result = await self._query(system_prompt, user_prompt, response_format="json")
        try:
            return json.loads(result)
        except:
            return {"connection_message": "Hi, noticed your profile and would love to stay in touch.", "dm_1": "Thanks for connecting!"}

    async def qualify_lead(self, prospect_data: Dict[str, Any], icp_criteria: str) -> Dict[str, Any]:
        system_prompt = "You are a lead qualification specialist. Score the prospect against our ICP and assign a tier."
        user_prompt = f"ICP Criteria: {icp_criteria}\n\nProspect Data: {json.dumps(prospect_data)}\n\nReturn JSON with lead_tier (tier_1_whale | tier_2_qualified | tier_3_discard), icp_score (0-100), and reasoning."
        result = await self._query(system_prompt, user_prompt, response_format="json")
        try:
            return json.loads(result)
        except:
            return {"lead_tier": "tier_3_discard", "icp_score": 0, "reasoning": "Failed to qualify."}

ai = AIWrapper()
