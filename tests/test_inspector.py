import pytest
import asyncio
import aiohttp
from src.utils import generate_domain_candidates, sanitize_slug
from src.tech_inspector import TechInspector
from src.ibge_collector import fetch_all_cities

def test_sanitize_slug():
    assert sanitize_slug("São Paulo") == "saopaulo"
    assert sanitize_slug("Olho d'Água") == "olhodagua"
    assert sanitize_slug("Santa Bárbara d'Oeste") == "santabarbaradoeste"

def test_generate_domain_candidates():
    candidates = generate_domain_candidates("São Paulo", "SP")
    assert "https://www.saopaulo.sp.gov.br" in candidates
    assert "https://saopaulo.sp.gov.br" in candidates
    assert "https://www.prefeiturasaopaulo.sp.gov.br" in candidates

def test_tech_inspector_wordpress():
    inspector = TechInspector()
    headers = {"X-Powered-By": "WordPress 6.4", "Server": "Nginx/1.18.0"}
    html = '<html><head><meta name="generator" content="WordPress 6.4"></head><body><link rel="stylesheet" href="/wp-content/themes/style.css"></body></html>'
    
    res = inspector.inspect(headers, html)
    assert "WordPress" in res["cms"]
    assert "Nginx" in res["servers"]

def test_tech_inspector_php_bootstrap():
    inspector = TechInspector()
    headers = {"Set-Cookie": "PHPSESSID=123456", "Server": "Apache/2.4"}
    html = '<html><head><link rel="stylesheet" href="bootstrap.min.css"></head><body><div class="container row"></div></body></html>'
    
    res = inspector.inspect(headers, html)
    assert "PHP" in res["languages"]
    assert "Apache" in res["servers"]
    assert "Bootstrap" in res["frontend"]

@pytest.mark.asyncio
async def test_ibge_collector_mock(monkeypatch):
    class MockResponse:
        status = 200
        async def json(self):
            return [{
                "id": 3550308,
                "nome": "São Paulo",
                "microrregiao": {
                    "mesorregiao": {
                        "UF": {"sigla": "SP", "nome": "São Paulo"}
                    }
                }
            }]
        def raise_for_status(self):
            pass
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc_val, exc_tb):
            pass

    def mock_get(*args, **kwargs):
        return MockResponse()

    monkeypatch.setattr(aiohttp.ClientSession, "get", mock_get)

    async with aiohttp.ClientSession() as session:
        cities = await fetch_all_cities(session)
        assert len(cities) == 1
        assert cities[0]["name"] == "São Paulo"
        assert cities[0]["state_uf"] == "SP"
