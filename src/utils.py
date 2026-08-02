import unicodedata
import re

def normalize_text(text: str) -> str:
    if not text:
        return ""
    nfkd_form = unicodedata.normalize('NFKD', text)
    only_ascii = nfkd_form.encode('ASCII', 'ignore').decode('utf-8')
    return only_ascii.lower().strip()

def sanitize_slug(text: str) -> str:
    normalized = normalize_text(text)
    sanitized = re.sub(r'[^a-z0-9]', '', normalized)
    return sanitized

def generate_domain_candidates(city_name: str, state_uf: str) -> list[str]:
    slug = sanitize_slug(city_name)
    uf = state_uf.lower().strip()
    
    clean_name = re.sub(r'\b(de|da|do|das|dos|d)\b', '', normalize_text(city_name))
    slug_short = re.sub(r'[^a-z0-9]', '', clean_name)
    
    candidates = [
        f"https://www.{slug}.{uf}.gov.br",
        f"https://{slug}.{uf}.gov.br",
        f"https://www.prefeitura{slug}.{uf}.gov.br",
        f"https://prefeitura{slug}.{uf}.gov.br",
        f"https://www.pm{slug}.{uf}.gov.br",
        f"https://pm{slug}.{uf}.gov.br",
        f"https://www.{slug}.gov.br",
        f"https://{slug}.gov.br",
    ]
    
    if slug_short and slug_short != slug:
        candidates.extend([
            f"https://www.{slug_short}.{uf}.gov.br",
            f"https://{slug_short}.{uf}.gov.br",
            f"https://www.prefeitura{slug_short}.{uf}.gov.br",
            f"https://prefeitura{slug_short}.{uf}.gov.br",
            f"https://www.pm{slug_short}.{uf}.gov.br",
            f"https://pm{slug_short}.{uf}.gov.br",
        ])
        
    candidates.extend([
        f"http://www.{slug}.{uf}.gov.br",
        f"http://{slug}.{uf}.gov.br",
        f"http://www.pm{slug}.{uf}.gov.br",
        f"http://pm{slug}.{uf}.gov.br",
    ])
    
    seen = set()
    unique_candidates = []
    for url in candidates:
        if url not in seen:
            seen.add(url)
            unique_candidates.append(url)
            
    return unique_candidates
