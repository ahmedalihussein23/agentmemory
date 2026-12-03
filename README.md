# AgentMemory Local

A local-first SQLite memory store for agent workflows and developer tools. It keeps notes scoped to a project, supports simple lexical search, optional expiration, export through JSON CLI output, and explicit deletion.

## What it does

- Stores user-approved text in a local SQLite database.
- Scopes list/search operations to a named project.
- Provides tag-aware lexical search with deterministic ranking.
- Supports TTL, expiration filtering, purge, item deletion, and project-wide deletion.
- Uses only Python's standard library; no network or model dependency.

## Install

Python 3.11+.

```bash
python -m venv .venv
# activate the environment, then:
python -m pip install .
```

Set `AGENTMEMORY_DB` or pass `--db` to choose the database path. The default is `agentmemory.sqlite3` in the current directory.

## Quick start

```bash
agentmemory --db ./state/memory.sqlite3 add my-repo "The integration tests use a local fixture" --tag testing --ttl-seconds 604800
agentmemory --db ./state/memory.sqlite3 search my-repo "integration fixture"
agentmemory --db ./state/memory.sqlite3 list my-repo
agentmemory --db ./state/memory.sqlite3 delete 1
agentmemory --db ./state/memory.sqlite3 delete-project my-repo
```

The CLI does not create missing parent directories. Create the chosen parent explicitly and ensure it has appropriate local permissions.

## Compatibility and architecture

| Surface | Status |
|---|---|
| Python 3.11+ CLI/library | Implemented and locally tested |
| SQLite | Python standard library; local file |
| Semantic/vector search | Not implemented |
| Agent platforms | No adapters supplied; integrate through the library/API you build |
| Cloud synchronization | Not implemented |

The library exposes `MemoryStore` for applications. It does not automatically observe conversations or ingest tool output; callers must decide what to save.

## Comparison

This MVP is intentionally smaller than hosted or semantic memory platforms such as Mem0. Its useful distinction is user-controlled local storage with standard-library-only operation, project boundaries, expiry, and deletion. No retrieval-quality benchmark or compatibility claim against those systems has been performed.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests use temporary SQLite databases and cover project isolation, lexical search, expiry, deletion, validation, and the API path used by the CLI. No external model or service is contacted.

## Privacy and limitations

Database contents are stored as readable local SQLite data, not encrypted. Protect the file with operating-system permissions and do not store secrets. Search is lexical rather than semantic. This project has not undergone an external security audit.

## License

MIT; see [LICENSE](LICENSE).
