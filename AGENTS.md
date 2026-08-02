# Diretrizes para Agentes de Inteligência Artificial (AGENTS.md)

Este documento define as convenções, regras de arquitetura, política de linguagem e procedimentos operacionais que **devem** ser seguidos por qualquer Agente de IA ou assistente de código que atuar neste repositório.

---

## 1. Visão Geral do Projeto
O **Prefeitura Tech Inspector** é uma ferramenta assíncrona em Python desenvolvida para catalogar e analisar a pilha de tecnologia (*tech stack*) de todas as prefeituras do Brasil.

---

## 2. Política de Idioma (Language Policy)
- **Código-Fonte (Python)**: Todo o código-fonte (nomes de variáveis, funções, classes, arquivos, exceções e logs) DEVE ser escrito em **Inglês**.
- **Documentação (`README.md`, `AGENTS.md`)**: A documentação legível por humanos DEVE ser escrita em **Português**.
- **Comentários de Código**: Mantenha o código autoexplicativo (Clean Code). **Não adicione comentários redundantes** ou descritivos dentro dos arquivos `.py`.

---

## 3. Diretrizes de Arquitetura e Código Limpo (Clean Code)
1. **Modularidade em `src/`**: Manter responsabilidades desacopladas:
   - `src/ibge_collector.py`: Coleta de dados via API e datasets externos.
   - `src/utils.py`: Sanitização de strings e geração de candidatos a domínio.
   - `src/crawler.py`: Requisições assíncronas I/O e controle de concorrência.
   - `src/tech_inspector.py`: Inspeção de assinaturas e padrões no HTML/Headers.
   - `src/storage.py`: Persistência incremental de dados.
2. **I/O Assíncrono com `aiohttp` / `asyncio`**:
   - Nunca utilizar bibliotecas síncronas bloqueantes (como `requests` ou `urllib3`) na esteira de varredura.
   - O controle de concorrência deve ser rigorosamente mantido com `asyncio.Semaphore`.
3. **Persistência Incremental e Limpeza**:
   - Garantir que execuções possam salvar dados em tempo real para sobreviver a interrupções.
   - Manter a opção de reset/limpeza dos arquivos `data/` antes de cada início de varredura completa para evitar duplicação.

---

## 4. Procedimentos de Teste e Validação
- **Testes Unitários**: Mantidos no diretório `tests/`.
- **Comando de Teste**: Antes de qualquer commit, os testes devem ser validados via `python3 -m pytest`.
- **Verificação Empírica**: Nenhuma alteração deve ser declarada como concluída sem a execução de teste funcional ou de validação sintática.

---

## 5. Instruções de Execução do Projeto

### Instalação de Dependências
```bash
pip install -r requirements.txt
```

### Rodar Varredura Completa
```bash
python3 main.py --concurrency 100 --timeout 10
```

### Rodar Suíte de Testes
```bash
python3 -m pytest
```
