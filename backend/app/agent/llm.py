"""LLM provider abstraction with fallback."""
import json
import re
from typing import Dict, Any, Optional, List
from abc import ABC, abstractmethod

from app.core.config import settings


class LLMProvider(ABC):
    """Abstract LLM provider"""
    
    @abstractmethod
    async def generate(self, prompt: str, system: Optional[str] = None, **kwargs) -> str:
        """Generate text from prompt"""
        pass
    
    @abstractmethod
    async def generate_json(self, prompt: str, system: Optional[str] = None, **kwargs) -> Dict:
        """Generate JSON from prompt"""
        pass


class MockLLMProvider(LLMProvider):
    """Deterministic local provider used when no API key is configured."""
    
    async def generate(self, prompt: str, system: Optional[str] = None, **kwargs) -> str:
        text = prompt.lower()
        if "parse this query" in text or "intent parser" in (system or "").lower():
            goal = re.sub(r"\bparse this query:\s*", "", prompt, flags=re.I)
            sector_match = re.search(r"sector\s*\d+[a-z]?", goal, flags=re.I)
            budget_match = re.search(r"(?:under|below|upto|up to|budget(?: of)?|₹|rs\.?)\s*(?:₹|rs\.?)?\s*(\d+)\s*(k|000)?", goal, flags=re.I)
            budget_max = None
            if budget_match:
                budget_max = int(budget_match.group(1)) * (1000 if budget_match.group(2) and budget_match.group(2).lower() == "k" else 1)
                if budget_match.group(2) and budget_match.group(2).lower() == "000":
                    budget_max = int(budget_match.group(1))
            gender = "female" if re.search(r"\b(woman|female|girls?|ladies?)\b", goal, flags=re.I) else "male" if re.search(r"\b(man|male|boys?)\b", goal, flags=re.I) else None
            shift = "night" if "night shift" in goal.lower() else "day" if "day shift" in goal.lower() else None
            amenities = [a for a in ("wifi", "ac", "cctv", "parking", "security") if a in goal.lower()]
            room_type = next((value for value in ("single", "double", "triple", "shared") if re.search(rf"\b{value}\b", goal, flags=re.I)), None)
            if not room_type and re.search(r"\bcouple\b", goal, flags=re.I):
                room_type = "double"
            return json.dumps({
                "sector": sector_match.group(0).title() if sector_match else None,
                "area": "Greater Noida" if "greater noida" in goal.lower() else "Noida" if "noida" in goal.lower() else None,
                "budget_max": budget_max,
                "gender": gender,
                "shift_timing": shift,
                "amenities": amenities,
                "room_type": room_type,
                "query": goal,
            })
        if "available tools" in (system or "").lower() or "plan the tool execution" in text:
            tools = [{"name": "search_listings", "reason": "Find listings that match the parsed constraints"}]
            if any(keyword in text for keyword in ("safe", "safety", "cctv", "security", "night", "female", "woman", "women")):
                tools.append({"name": "get_safety_score", "reason": "Verify area and listing safety evidence"})
            if any(keyword in text for keyword in ("scam", "trusted", "avoid", "suspicious")):
                tools.append({"name": "detect_scam", "reason": "Exclude listings with scam indicators"})
            if any(keyword in text for keyword in ("rent", "fair", "market", "budget", "cheap", "affordable", "premium", "luxury", "cheapest")):
                tools.append({"name": "check_rent_fairness", "reason": "Compare rent against local comparables"})
            if any(keyword in text for keyword in ("commute", "office", "metro", "close", "near")):
                tools.append({"name": "calc_commute", "reason": "Estimate commute time and cost"})
            return json.dumps({"tools": tools})
        if "critic agent" in (system or "").lower():
            return json.dumps({"verified": True, "unsupported_claims": [], "feedback": "All surfaced claims are backed by tool outputs"})
        return "These recommendations are synthesized only from the tool evidence in this run. Safety claims should be treated as synthetic demo data, not real-world assurance."
    
    async def generate_json(self, prompt: str, system: Optional[str] = None, **kwargs) -> Dict:
        """Mock JSON generation"""
        response = await self.generate(prompt, system, **kwargs)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"result": response}


class GroqProvider(LLMProvider):
    """Groq/Llama provider"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        try:
            from groq import AsyncGroq
            self.client = AsyncGroq(api_key=api_key)
            self.model = "llama-3.1-70b-versatile"
        except Exception as e:
            raise ImportError(f"Failed to import Groq: {e}")
    
    async def generate(self, prompt: str, system: Optional[str] = None, **kwargs) -> str:
        """Generate with Groq"""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=kwargs.get("temperature", 0.2),
            max_tokens=kwargs.get("max_tokens", 1024)
        )
        return response.choices[0].message.content
    
    async def generate_json(self, prompt: str, system: Optional[str] = None, **kwargs) -> Dict:
        """Generate JSON with Groq"""
        response = await self.generate(prompt, system, **kwargs)
        clean = response.strip()
        if clean.startswith("```"):
            clean = clean.split("```", 2)[1].removeprefix("json").strip()
        return json.loads(clean)


class GeminiProvider(LLMProvider):
    """Google Gemini provider"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel("gemini-1.5-flash")
        except Exception as e:
            raise ImportError(f"Failed to import Gemini: {e}")
    
    async def generate(self, prompt: str, system: Optional[str] = None, **kwargs) -> str:
        """Generate with Gemini"""
        response = await self.model.generate_content_async(f"{system}\n\n{prompt}" if system else prompt)
        return response.text
    
    async def generate_json(self, prompt: str, system: Optional[str] = None, **kwargs) -> Dict:
        """Generate JSON with Gemini"""
        response = await self.generate(prompt, system, **kwargs)
        clean = response.strip()
        if clean.startswith("```"):
            clean = clean.split("```", 2)[1].removeprefix("json").strip()
        return json.loads(clean)


class LLMRouter:
    """Routes requests to appropriate LLM with fallback"""
    
    def __init__(self):
        self.providers: List[LLMProvider] = []
        
        # Initialize providers based on settings
        if settings.groq_api_key:
            try:
                self.providers.append(GroqProvider(settings.groq_api_key))
            except Exception:
                pass
        
        if settings.gemini_api_key:
            try:
                self.providers.append(GeminiProvider(settings.gemini_api_key))
            except Exception:
                pass
        
        # Always add mock as fallback
        self.providers.append(MockLLMProvider())
    
    async def generate(self, prompt: str, system: Optional[str] = None, **kwargs) -> str:
        """Generate with fallback"""
        last_error: Optional[Exception] = None
        
        for provider in self.providers:
            try:
                return await provider.generate(prompt, system, **kwargs)
            except Exception as exc:
                last_error = exc
                continue
        
        raise RuntimeError(f"All LLM providers failed: {last_error}")
    
    async def generate_json(self, prompt: str, system: Optional[str] = None, **kwargs) -> Dict:
        """Generate JSON with fallback"""
        last_error: Optional[Exception] = None
        
        for provider in self.providers:
            try:
                return await provider.generate_json(prompt, system, **kwargs)
            except Exception as exc:
                last_error = exc
                continue
        
        raise RuntimeError(f"All LLM providers failed: {last_error}")


# Global LLM router instance
llm_router = LLMRouter()
