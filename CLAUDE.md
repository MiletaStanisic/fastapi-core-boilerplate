# CLAUDE

Use this repo as a strict backend starter, not as a throwaway prototype.

## Execution policy

1. Follow `AGENTS.md` and all local skills listed in `skills-lock.json`.
2. Run `python scripts/skills-verify.py` before substantial code edits.
3. Validate all request bodies and environment variables with schemas.
4. Keep handlers thin; move business logic to dedicated modules.
5. Before finalizing, run:

```bash
make lint
make test
make build
```
