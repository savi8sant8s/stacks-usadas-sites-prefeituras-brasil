import re
from typing import Dict, List, Set
from bs4 import BeautifulSoup

TECHNOLOGY_PATTERNS = {
    "CMS": {
        "WordPress": {
            "headers": {"x-powered-by": [r"wordpress"]},
            "html": [r"wp-content", r"wp-includes", r'<meta[^>]+name=["\']generator["\'][^>]+content=["\']WordPress', r"wp-json"],
        },
        "Joomla": {
            "headers": {"x-powered-by": [r"joomla"]},
            "html": [r"/media/system/js/", r'<meta[^>]+name=["\']generator["\'][^>]+content=["\']Joomla', r"option=com_"],
        },
        "Drupal": {
            "headers": {"x-generator": [r"drupal"], "expires": [r"19 Nov 1978"]},
            "html": [r"Drupal\.settings", r"sites/all/themes", r'<meta[^>]+name=["\']generator["\'][^>]+content=["\']Drupal'],
        },
        "GovBR / Plone": {
            "headers": {"x-powered-by": [r"plone"]},
            "html": [r"portal_css", r"plone-structure", r'content=["\']Plone'],
        },
        "vtex": {
            "headers": {"x-vtex-backend": [r".*"]},
            "html": [r"vteximg\.com\.br", r"vtex\.cmc"],
        }
    },
    "Programming Language / Backend": {
        "PHP": {
            "headers": {"x-powered-by": [r"php"], "set-cookie": [r"PHPSESSID"]},
            "html": [r"\.php\?"],
        },
        "ASP.NET": {
            "headers": {"x-powered-by": [r"asp\.net"], "x-aspnet-version": [r".*"], "set-cookie": [r"ASP\.NET_SessionId"]},
            "html": [r"__VIEWSTATE", r"__EVENTTARGET"],
        },
        "Java": {
            "headers": {"x-powered-by": [r"jsp", r"servlet", r"jboss", r"wildfly"], "set-cookie": [r"JSESSIONID"]},
            "html": [r"\.do\?", r"\.action\?"],
        },
        "Python": {
            "headers": {"server": [r"gunicorn", r"uvicorn", r"werkzeug"], "set-cookie": [r"csrftoken", r"sessionid"]},
            "html": [],
        },
        "Node.js": {
            "headers": {"x-powered-by": [r"express"]},
            "html": [],
        }
    },
    "Web Server": {
        "Nginx": {
            "headers": {"server": [r"nginx"]},
            "html": [],
        },
        "Apache": {
            "headers": {"server": [r"apache"]},
            "html": [],
        },
        "IIS": {
            "headers": {"server": [r"microsoft-iis"]},
            "html": [],
        },
        "LiteSpeed": {
            "headers": {"server": [r"litespeed"]},
            "html": [],
        },
        "Cloudflare": {
            "headers": {"server": [r"cloudflare"], "cf-ray": [r".*"]},
            "html": [],
        }
    },
    "Frontend Frameworks & Libraries": {
        "Bootstrap": {
            "headers": {},
            "html": [r"bootstrap(?:\.min)?\.(?:css|js)", r'class=["\'][^"\']*\b(?:col-(?:xs|sm|md|lg|xl)|container|row)\b'],
        },
        "jQuery": {
            "headers": {},
            "html": [r"jquery(?:\.min)?\.js"],
        },
        "React": {
            "headers": {},
            "html": [r"data-reactroot", r"react-dom"],
        },
        "Vue.js": {
            "headers": {},
            "html": [r"data-v-[a-f0-9]", r"vue(?:\.min)?\.js"],
        },
        "Angular": {
            "headers": {},
            "html": [r"ng-version", r"ng-app"],
        },
        "Tailwind CSS": {
            "headers": {},
            "html": [r"tailwind(?:\.min)?\.css"],
        }
    }
}

class TechInspector:
    def inspect(self, headers: Dict[str, str], html_content: str) -> Dict[str, List[str]]:
        detected: Dict[str, Set[str]] = {
            "cms": set(),
            "languages": set(),
            "servers": set(),
            "frontend": set()
        }
        
        lower_headers = {k.lower(): v for k, v in headers.items()}

        for category, tech_dict in TECHNOLOGY_PATTERNS.items():
            for tech_name, rules in tech_dict.items():
                match_found = False
                
                header_rules = rules.get("headers", {})
                for h_name, patterns in header_rules.items():
                    h_val = lower_headers.get(h_name.lower(), "")
                    if h_val:
                        for pattern in patterns:
                            if re.search(pattern, h_val, re.IGNORECASE):
                                match_found = True
                                break
                    if match_found:
                        break

                if not match_found and html_content:
                    html_rules = rules.get("html", [])
                    for pattern in html_rules:
                        if re.search(pattern, html_content, re.IGNORECASE):
                            match_found = True
                            break

                if match_found:
                    if category == "CMS":
                        detected["cms"].add(tech_name)
                    elif category == "Programming Language / Backend":
                        detected["languages"].add(tech_name)
                    elif category == "Web Server":
                        detected["servers"].add(tech_name)
                    elif category == "Frontend Frameworks & Libraries":
                        detected["frontend"].add(tech_name)

        if html_content:
            try:
                soup = BeautifulSoup(html_content, 'html.parser')
                meta_gen = soup.find('meta', attrs={'name': lambda x: x and x.lower() == 'generator'})
                if meta_gen and meta_gen.get('content'):
                    detected["cms"].add(f"Generator: {meta_gen['content']}")
            except Exception:
                pass

        return {
            "cms": sorted(list(detected["cms"])),
            "languages": sorted(list(detected["languages"])),
            "servers": sorted(list(detected["servers"])),
            "frontend": sorted(list(detected["frontend"]))
        }
