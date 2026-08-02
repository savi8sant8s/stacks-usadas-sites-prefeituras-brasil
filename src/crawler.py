import asyncio
import logging
import ssl
import aiohttp
from typing import Dict, Any, Optional
from src.utils import generate_domain_candidates
from src.tech_inspector import TechInspector

logger = logging.getLogger(__name__)

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 (PrefeituraTechInspector/1.0)"

class AsyncCrawler:
    def __init__(self, concurrency: int = 20, timeout: int = 15):
        self.concurrency = concurrency
        self.timeout = timeout
        self.semaphore = asyncio.Semaphore(concurrency)
        self.inspector = TechInspector()

    async def _fetch_url(self, session: aiohttp.ClientSession, url: str) -> Optional[Dict[str, Any]]:
        client_timeout = aiohttp.ClientTimeout(total=self.timeout, connect=2.5)
        try:
            async with session.get(url, timeout=client_timeout, allow_redirects=True, ssl=False) as response:
                status = response.status
                if status < 400:
                    headers = dict(response.headers)
                    try:
                        text = await response.text(errors='ignore')
                    except Exception:
                        text = ""
                    return {
                        "final_url": str(response.url),
                        "status": status,
                        "headers": headers,
                        "html": text
                    }
        except (aiohttp.ClientError, asyncio.TimeoutError, ssl.SSLError, Exception):
            return None
        return None

    async def process_city(self, session: aiohttp.ClientSession, city: Dict[str, Any]) -> Dict[str, Any]:
        async with self.semaphore:
            candidates = []
            if city.get("known_url"):
                candidates.append(city["known_url"])
                
            generated = generate_domain_candidates(city["name"], city["state_uf"])
            for g_url in generated:
                if g_url not in candidates:
                    candidates.append(g_url)
            
            result = {
                "ibge_id": city["ibge_id"],
                "name": city["name"],
                "state_uf": city["state_uf"],
                "state_name": city["state_name"],
                "domain_found": None,
                "status_code": None,
                "cms": [],
                "languages": [],
                "servers": [],
                "frontend": [],
                "error": None
            }

            for candidate_url in candidates:
                res = await self._fetch_url(session, candidate_url)
                if res:
                    result["domain_found"] = res["final_url"]
                    result["status_code"] = res["status"]
                    
                    techs = self.inspector.inspect(res["headers"], res["html"])
                    result["cms"] = techs["cms"]
                    result["languages"] = techs["languages"]
                    result["servers"] = techs["servers"]
                    result["frontend"] = techs["frontend"]
                    return result

            result["error"] = "Domain not found or unresponsive"
            return result
