# Estudo de Stacks Tecnológicas dos Sites das Prefeituras do Brasil

## Visão Geral
Este projeto é uma solução automatizada em Python desenvolvida para catalogar, validar e analisar as tecnologias (CMS, linguagens backend, servidores web e frameworks frontend) utilizadas por todos os 5.570+ municípios brasileiros.

O pipeline combina dados oficiais do IBGE com repositórios abertos e uma engine de varredura assíncrona de alta performance (`aiohttp`/`asyncio`).

---

## Arquitetura e Módulos do Sistema

1. **Coletor IBGE e Base Aberta (`src/ibge_collector.py`)**:
   - Obtém a lista oficial de municípios via API REST do IBGE (`https://servicodados.ibge.gov.br/api/v1/localidades/municipios`).
   - Mapeia URLs conhecidas a partir da base aberta pública do GitHub (`franklinbaldo/sites_prefeituras`).

2. **Gerador de Domínios (`src/utils.py`)**:
   - Sanitiza nomes de cidades, remove conectores (*de, da, do, das, dos, d'*) e gera permutações de domínios (.gov.br, .uf.gov.br, pm...gov.br).

3. **Crawler Assíncrono (`src/crawler.py`)**:
   - Realiza requisições HTTP/HTTPS concorrentes controladas por semáforo (`asyncio.Semaphore`).
   - Tolera falhas de SSL, timeouts de conexão e redirecionamentos.

4. **Inspetor de Tecnologias (`src/tech_inspector.py`)**:
   - Analisa cabeçalhos HTTP (`X-Powered-By`, `Server`, `Set-Cookie`) e impressões digitais no HTML (`<meta generator>`, rotas de assets, frameworks JS).
   - Detecta WordPress, Joomla, Drupal, GovBR/Plone, PHP, ASP.NET, Java, Laravel, Ruby on Rails, Python, Apache, Nginx, Cloudflare, Bootstrap, React, Vue, etc.

5. **Gerenciador de Armazenamento (`src/storage.py`)**:
   - Grava resultados incrementalmente em `data/prefeituras_tech.csv` e exporta o dataset em `data/prefeituras_tech.json`.

---

## Instalação e Configuração

### Opção 1: Utilizando Conda
```bash
conda env create -f environment.yml
conda activate prefeitura-tech-inspector
```

### Opção 2: Utilizando venv e Pip
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Como Executar

### Execução Completa (Todos os ~5.570 Municípios)
```bash
python3 main.py --concurrency 100 --timeout 10
```

### Teste Rápido de Amostra (Ex: 20 primeiros municípios)
```bash
python3 main.py --limit 20
```

### Executar Testes Unitários
```bash
python3 -m pytest
```

---

## Estrutura do Dataset Gerado (`data/`)

Os resultados são gravados na pasta `data/`:
- **`data/prefeituras_tech.csv`**: Tabela CSV contendo `ibge_id`, `name`, `state_uf`, `state_name`, `domain_found`, `status_code`, `cms`, `languages`, `servers`, `frontend`, `error`.
- **`data/prefeituras_tech.json`**: Arquivo JSON estruturado contendo a lista completa de objetos analisados.
