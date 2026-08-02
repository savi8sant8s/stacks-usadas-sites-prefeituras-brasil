import logging
import aiohttp
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

IBGE_CITIES_API_URL = "https://servicodados.ibge.gov.br/api/v1/localidades/municipios"

async def fetch_all_cities(session: aiohttp.ClientSession) -> List[Dict[str, Any]]:
    async with session.get(IBGE_CITIES_API_URL, timeout=30) as response:
        response.raise_for_status()
        data = await response.json()
        
        cities = []
        for item in data:
            micro = item.get("microrregiao") or {}
            meso = micro.get("mesorregiao") or {}
            uf_dict = meso.get("UF") or {}
            
            if not uf_dict.get("sigla"):
                reg_imed = item.get("regiao-imediata") or {}
                reg_inter = reg_imed.get("regiao-intermediaria") or {}
                uf_dict = reg_inter.get("UF") or {}
                
            city_info = {
                "ibge_id": item.get("id"),
                "name": item.get("nome"),
                "state_uf": uf_dict.get("sigla", ""),
                "state_name": uf_dict.get("nome", "")
            }
            cities.append(city_info)
            
        logger.info(f"Fetched {len(cities)} cities from IBGE API.")
        return cities
