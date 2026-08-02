# Guidelines for AI Agents

## Core Principles
1. **Clean Code & Modularity**: Keep modules decoupled inside `src/`.
2. **Language Policy**:
   - Source code, variable names, functions, and inline structure MUST be written in **English**.
   - Documentation (`README.md`, `AGENTS.md`) MUST be written in **Portuguese**.
   - Code comments: Keep code self-documenting; avoid cluttering clean code with redundant inline comments.
3. **Asynchronous I/O**: Use `aiohttp` and `asyncio` for non-blocking I/O. Control concurrency using `asyncio.Semaphore`.
4. **Data Persistence**: Ensure incremental appending so long-running scans can survive interruptions.
5. **Testing**: Maintain unit tests under `tests/` and verify before committing.
