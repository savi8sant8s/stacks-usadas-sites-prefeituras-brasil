# Brazilian City Hall Website Tech Stack Inspector

## Overview
This project provides an automated, scalable python-based pipeline to discover, validate, and analyze the technology stacks (CMS, programming languages, web servers, frontend frameworks) used by all 5,570+ municipal websites (prefeituras) across Brazil.

## Architecture & Features
1. **IBGE API Collector (`src/ibge_collector.py`)**: Fetches the complete official list of Brazilian municipalities directly from IBGE's REST API (`https://servicodados.ibge.gov.br/api/v1/localidades/municipios`).
2. **Async Domain Crawler (`src/crawler.py`)**: Uses `aiohttp` and `asyncio` with concurrency control via semaphores. It generates normalized domain permutations (`.gov.br`, `.uf.gov.br`, `prefeitura...`) and validates live HTTP/HTTPS endpoints.
3. **Technology Inspector (`src/tech_inspector.py`)**: Analyzes HTTP response headers (e.g. `X-Powered-By`, `Server`, `Set-Cookie`) and HTML content (meta tags, static asset paths, JS objects) to detect technologies (WordPress, Joomla, Drupal, GovBR/Plone, PHP, ASP.NET, Java, Apache, Nginx, Cloudflare, Bootstrap, React, Vue, etc.).
4. **Incremental Storage (`src/storage.py`)**: Appends scan results incrementally into `data/prefeituras_tech.csv` to ensure data persistence even if interrupted, and exports a clean final JSON file (`data/prefeituras_tech.json`).

---

## Requirements & Environment Setup

### Environment Setup with Conda
```bash
conda env create -f environment.yml
conda activate prefeitura-tech-inspector
```

### Setup with Standard Pip
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Execution Guide

### Run full scan (all ~5,570 Brazilian municipalities)
```bash
python3 main.py --concurrency 30 --timeout 15
```

### Run quick sample test (e.g., first 20 cities)
```bash
python3 main.py --limit 20
```

### Run Unit Tests
```bash
python3 -m pytest
```

---

## Output Data Structure
Results are saved to the `data/` directory:
- **`data/prefeituras_tech.csv`**: Contains `ibge_id`, `name`, `state_uf`, `state_name`, `domain_found`, `status_code`, `cms`, `languages`, `servers`, `frontend`, `error`.
- **`data/prefeituras_tech.json`**: Structured JSON representation of all analyzed municipal sites.
