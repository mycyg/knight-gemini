# Release, Migration & Live Verification Checklist (Stages 5–6)

## Stage 5 — Pre-Commit & Public-Repo Hygiene (Always)
1. **Clean temporary artifacts**: Remove all `/private/tmp/mcs-*` staging dirs, `.sb` profiles, prompt files, and temporary `git worktree` checkouts + branches via `swarm_ops.py cleanup`.
2. **Stage intentionally**: Add only intended release files; leave unrelated pre-existing untracked files untouched.
3. **Run privacy & diff gates**:
   - `python3 ~/.agents/skills/multi-cli-swarm/scripts/swarm_ops.py audit --git-staged <repo> --output /private/tmp/mcs-release-audit.json`
   - `git diff --check`
4. **Update `CHANGELOG.md`** (if present) with concise, factual entries covering every major module and test suite result.
5. **Run final full test gate** after the last edit (`typecheck`, `build`, unit tests, E2E suites, linters).
6. **Commit cleanly** with a title describing what actually changed. Never `git push` unless explicitly requested.

---

## Stage 6 — Optional Live DB Migration, Real API Check & Rollout

Execute only when the repository powers a live local/remote database or service and the user requested rollout.

### 1. Consistent Online Database Backup (SQLite example)
- Check disk space (`df -h`) first.
- Use SQLite's online `.backup()` API (handles WAL mode cleanly without stopping writes) into a timestamped `0o600` backup file.
- Run `PRAGMA quick_check` on the backup and assert `ok`.
- Record pre-migration row counts of critical tables (**counts only — never print row content**).

### 2. Idempotent Additive Schema Migration
- Run idempotent `CREATE TABLE IF NOT EXISTS` / `CREATE INDEX IF NOT EXISTS` / trigger init inside a transaction with `busy_timeout`.
- Verify all new schema objects exist in `sqlite_master` and assert pre-existing core table row counts did not drop.

### 3. Build & Clean Service Reload
- Confirm runtime package links/bundles point to freshly built artifacts.
- Reload or restart the service cleanly (e.g. `launchctl kickstart -k gui/$(id -u)/<label>` on macOS).
- Wait for readiness and inspect startup stdout/stderr logs (redacting any tokens in displayed lines) for zero startup errors.

### 4. Non-Destructive Real API & Probe Verification
- Hit every new/modified HTTP or RPC endpoint using read-only / dry-run modes first (e.g. health checks, status endpoints, dry-run previews, sanitized export leak checks).
- Trigger a clean self-check endpoint if available and confirm zero active errors/warnings.
- Run an isolated real-API handshake probe (never mutating production user data) if the project provides one.
