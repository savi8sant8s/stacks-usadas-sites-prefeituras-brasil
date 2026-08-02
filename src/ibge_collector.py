import logging
import aiohttp
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

IBGE_CITIES_API_URL = "https://servicodados.ibge.gov.br/api/v1/localidades/municipios"

KNOWN_SITES_CSV_URL = "https://raw.githubusercontent.com/franklinbaldo/sites_prefeituras/master/sites_das_prefeituras_brasileiras.csv"

async def fetch_known_urls_map(session: aiohttp.ClientSession) -> Dict[int, str]:
    urls_map = {}
    try:
        async with session.get(KNOWN_SITES_CSV_URL, timeout=15) as resp:
            if resp.status == 200:
                text = await resp.text()
                lines = text.strip().splitlines()
                for line in lines[1:]:
                    parts = line.split(",")
                    if len(parts) >= 4:
                        try:
                            ibge_id = int(parts[0].strip())
                            url = parts[3].strip()
                            if url:
                                urls_map[ibge_id] = url
                        except ValueError:
                            continue
    except Exception as e:
        logger.warning(f"Could not fetch known sites dataset: {e}")
    return urls_map

async def fetch_all_cities(session: aiohttp.ClientSession) -> List[Dict[str, Any]]:
    known_urls = await fetch_known_urls_map(session)
    logger.info(f"Loaded {len(known_urls)} pre-cataloged municipal URLs from open dataset.")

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
                
            city_id = item.get("id")
            known_url = known_urls.get(city_id)

            city_info = {
                "ibge_id": city_id,
                "name": item.get("nome"),
                "state_uf": uf_dict.get("sigla", ""),
                "state_name": uf_dict.get("nome", ""),
                "known_url": known_url
            }
            cities.append(city_info)
            
        logger.info(f"Fetched {len(cities)} cities from IBGE API.")
        return cities
