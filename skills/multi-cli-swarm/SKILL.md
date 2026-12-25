---
name: multi-cli-swarm
description: >-
  Orchestrate multi-CLI parallel software delivery: the coordinator decomposes
  work into decoupled waves, dispatches non-sensitive modules in parallel to
  isolated, leak-audited Claude CLI workers (claude-opus-5-6 --effort ultracode
  under macOS Seatbelt), routes sensitive or domain-coupled modules and
  pragmatic business-flow code reviews (fixing small bugs inline without
  defensive bloat) to Codex CLI (gpt-6.3-astra high), integrates and runs full
  regression gates, and optionally performs safe DB backup/migration, live API
  verification, and rollout. Use when the user asks for multi-CLI swarm
  execution, Claude-implement + Codex-review workflows, or isolated parallel
  delivery with strict privacy/desensitization boundaries.
---

# Multi-CLI Swarm Delivery

## Overview

A general-purpose 6-stage software delivery protocol combining three distinct roles:

1. **Coordinator (primary agent)** — designs the blueprint, splits work by sensitivity, enforces isolation/leak audits, merges and wires modules, runs full regression gates, commits cleanly, and owns any live DB migration, real API verification, and rollout.
2. **Claude CLI workers** — implement decoupled, non-sensitive modules in parallel inside leak-audited temporary workspaces confined by macOS `sandbox-exec`.
3. **Codex CLI** — reviews every Claude worker's output for contract compliance and real business-flow bugs (fixing small bugs directly in place without defensive bloat), and directly implements sensitive/private-domain modules and complex cross-file wiring.

> **When NOT to use this skill**: Use Antigravity's native `/swarm` for in-app shared-board swarms, or `run-workflow` for internal subagent DAGs. Use `multi-cli-swarm` specifically when orchestrating external `claude` + `codex` CLIs with cross-model review and filesystem/privacy isolation.

---

## Dependencies

- Local CLIs on `PATH` (verify binary paths before launching; non-interactive shells may need explicit `PATH` exports such as `$HOME/.local/node24/bin:$HOME/.local/bin:/opt/homebrew/bin`):
  - `claude` (Claude Code CLI)
  - `codex` (OpenAI Codex CLI)
  - `git`, `python3` (or `uv`), and macOS `sandbox-exec` (on macOS hosts)
- No external Python packages required; [swarm_ops.py](./scripts/swarm_ops.py) uses Python 3 stdlib only.

---

## Default Configuration (Overridable per Run)

| Role | Default Command | Notes |
|---|---|---|
| **Parallel Implementer** | `LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC sandbox-exec -f <profile.sb> claude --print --model claude-opus-5-6 --effort ultracode --setting-sources user` | `--effort ultracode` runs an extended internal review loop; launch asynchronously with generous notification timeout (e.g. 900s) and wait for wakeup notifications — never poll in a loop. Always run with region desensitization enabled (see section below). |
| **Reviewer & Sensitive Implementer** | `codex exec -m gpt-6.3-astra -c 'model_reasoning_effort="high"'` | Run inside each Claude staging workspace for review + inline fixes, or in a dedicated `git worktree` / main repo for sensitive modules and wiring. |
| **Wave Concurrency** | 3–6 parallel workers per wave | Keeps CLI subscription quotas healthy and merge conflicts minimal. |

If the user requests different models or effort levels, override cleanly for that run. Keep Claude region desensitization ON by default unless the user explicitly disables it.

---

## Claude Region & Identity Desensitization (Mandatory for Claude Lane)

Whenever dispatching work to `claude`, enforce all five layers so nothing in the workspace, prompt, or runtime environment exposes user residency (especially China/CN-identity indicators) or private local context:

1. **Route-level exclusion (never send region-coupled code to Claude)**
   - Modules touching CN/region-specific platforms, enterprises, websites, or private personal data (e.g. WeChat/iLink, Feishu/Lark, DingTalk, Alipay, Mijia, CN LLM/cloud providers, CN web URLs/mirrors, local personal memory/chat DBs) belong exclusively in the **Codex lane**. Never copy them into a Claude staging directory or reference them in a Claude prompt.
2. **Neutral staging & prompt wording (IPs, enterprises, websites, locations, IDs)**
   - Write Claude prompts in **clean, neutral technical English**. Strip project names, READMEs, comments, and `package.json` metadata that carry CN/owner/local signals; synthesize a neutral stub via `swarm_ops.py stage --minimal-pkg-name`.
   - **IP addresses**: Never include real public, LAN/private (`10.x`, `172.16-31.x`, `192.168.x`), or CN IPs; use only loopback (`127.0.0.1` / `::1`) or RFC 5737 documentation IPs (`192.0.2.x`, `198.51.100.x`, `203.0.113.x`).
   - **Enterprises & institutions**: Never include real CN company/institution names (ByteDance, Tencent, Alibaba, Huawei, Baidu, JD, Meituan, NetEase, Xiaomi, BYD, DJI, etc.) or regulatory/workplace self-references (`ICP备案`, `统一社会信用代码`, `等保`, `央企/国企/国内大厂`). Replace with neutral fictional names (e.g. `Northstar`, `Acme Corp`).
   - **Websites & URLs**: Never include `.cn` domains, CN web portals/docs/SaaS/mirrors (`qq.com`, `163.com`, `weibo.com`, `zhihu.com`, `csdn.net`, `gitee.com`, `bilibili.com`, `taobao.com`, `jd.com`, `aliyun.com`, `aliyuncs.com`, `myqcloud.com`, `volces.com`, `npmmirror.com`, `deepseek.com`, etc.). Use RFC 2606 domains (`example.com`, `example.org`, `example.invalid`) only.
   - **Locations, timezones & IDs**: Use `UTC` and abstract IDs (`item-001`) — never `Asia/Shanghai`, `+08:00`, `zh_CN`, CN cities, `+86` phones, CN resident IDs, or real user names.
   - If a pure algorithm genuinely needs generic Unicode/CJK test cases, describe it neutrally as "CJK/non-ASCII Unicode handling" with abstract characters only (never region/user identity context), and still run `audit --cn-desensitize`.
   - **No gratuitous disclaimers**: never write prose like "do not read WeChat/Chinese data" inside a Claude prompt — naming forbidden items leaks them. Enforce boundaries structurally via `stage` + `seat`.
3. **Runtime environment neutralization**
   - Always override locale and timezone when spawning Claude: `LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC` (never inherit `zh_CN.UTF-8` or `Asia/Shanghai`).
   - Pass `--setting-sources user` so project-level `.claude/` configs containing local paths or Chinese instructions are not auto-loaded.
4. **Filesystem & history confinement (macOS Seatbelt)**
   - Run every Claude worker inside `sandbox-exec -f <profile.sb>` generated by `swarm_ops.py seat`, blocking repo `data/`, `backups/`, real source directories outside staging, `~/Library/Containers`, and `~/.claude/{history.jsonl,plans,sessions,projects}`.
5. **Fail-closed pre-launch audit**
   - Run `swarm_ops.py audit --target <workspace> <prompt-file> --cn-desensitize` (add `--ascii-only` whenever the slice needs no CJK test literals). Any hit (`exit 1`) blocks launch until fixed and re-audited to 0 violations.

---

## Quick Start

```bash
OPS=~/.agents/skills/multi-cli-swarm/scripts/swarm_ops.py

# 1. Stage an isolated workspace with only whitelisted clean files
python3 "$OPS" stage \
  --repo /path/to/repo \
  --dest /private/tmp/mcs-run1-workerA \
  --include src/utils.ts src/types.ts \
  --minimal-pkg-name worker-a \
  --output /private/tmp/mcs-run1-stage.json

# 2. Generate macOS Seatbelt sandbox profile blocking real repo data & local history
python3 "$OPS" seat \
  --workspace /private/tmp/mcs-run1-workerA \
  --deny-path /path/to/repo/data /path/to/repo/backups "$HOME/.dsh" "$HOME/.kin" \
  --out-sb /private/tmp/mcs-run1.sb \
  --output /private/tmp/mcs-run1-seat.json

# 3. Fail-closed leak & desensitization scan across staging dir + prompt file
python3 "$OPS" audit \
  --target /private/tmp/mcs-run1-workerA /private/tmp/mcs-run1-promptA.txt \
  --cn-desensitize \
  --output /private/tmp/mcs-run1-audit.json

# 4. After merge & verification, clean up temp dirs, .sb files, and git worktrees
python3 "$OPS" cleanup \
  --path /private/tmp/mcs-run1-workerA /private/tmp/mcs-run1.sb /private/tmp/mcs-run1-promptA.txt \
  --repo /path/to/repo \
  --worktree /private/tmp/mcs-run1-wt-sensitive \
  --branch mcs-run1-sensitive \
  --output /private/tmp/mcs-run1-cleanup.json
```

---

## Utility Scripts

[scripts/swarm_ops.py](./scripts/swarm_ops.py) provides four subcommands. Every subcommand requires `--output <file.json>` and prints only a brief status line to stdout:

- **`stage`**: Copies only explicitly whitelisted files/directories into `--dest`, automatically skipping `.git`, `node_modules`, `.venv`, `__pycache__`, `data`, `backups`, `.env*`, databases (`*.sqlite*`, `*.db`), and key material (`*.pem`, `*.key`). Supports `--minimal-pkg-name` to synthesize a clean neutral `package.json` instead of copying real project metadata.
- **`seat`**: Generates a macOS Seatbelt `(version 1)` profile denying read/write access to all `--deny-path` entries plus default sensitive user paths (`~/Library/Containers`, `~/.claude/{history.jsonl,plans,sessions,projects}`). Validates that no denied path is an ancestor of `--workspace`.
- **`audit`**: Scans `--target` files/directories and/or `--git-staged <repo>` for local home paths, platform IDs, secret tokens, non-example emails, and (when `--cn-desensitize` is set) CN platform/enterprise/region markers and optional `--extra-term` strings. Exits `0` only on zero violations; exits `1` otherwise.
- **`cleanup`**: Removes temporary staging paths (restricted to `/tmp` and `/private/tmp` unless `--allow-outside-tmp` is passed) and tears down temporary `git worktree` checkouts and branches.

---

## 6-Stage Delivery Workflow

### Stage 0 — Blueprint & Sensitivity Split (Coordinator)
1. Inspect the codebase and produce a concise implementation blueprint broken into decoupled waves/slices with explicit interfaces, default feature switches, and acceptance tests.
2. Partition every slice into one of two lanes:
   - **Claude Lane (Isolated)**: pure logic, standalone modules, state machines, UI components, generic backend libraries, and synthetic tests.
   - **Codex Lane (Direct / Worktree)**: private-channel adapters, credential/auth/user-data boundaries, real DB integration, and complex cross-file main-repo wiring.

### Stage 1 — Isolate, Confine & Audit Before Launch
1. For each Claude slice, run `swarm_ops.py stage` with only the minimal interface/type stubs needed. Never copy real `package.json`, `.env`, lockfiles with private registries, or sensitive reference files.
2. Draft each Claude prompt using [references/claude-worker-prompt.md](./references/claude-worker-prompt.md): pure technical contract, explicit output paths, and exact self-test command. No gratuitous disclaimers, lectures, or fake-sensitive examples.
3. Run `swarm_ops.py seat` to generate the `.sb` profile and smoke-test it if adding new deny paths (`sandbox-exec -f <sb> ls <denied-dir>` must fail with `Operation not permitted`).
4. Run `swarm_ops.py audit` across **every** staging workspace and prompt file. **Hard gate**: if exit code != 0, fix every hit and re-audit until 0 violations before invoking Claude.

### Stage 2 — Parallel Async Implementation
- Launch all Claude workers in parallel in the background (`--print --model claude-opus-5-6 --effort ultracode`, wrapped in `sandbox-exec` + neutral `LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC`).
- In parallel, launch Codex (`gpt-6.3-astra`, `high`) in a dedicated `git worktree` for any Codex-lane slices.
- Wait reactively for task completion notifications; do not poll in tight loops.

### Stage 3 — Pragmatic Cross-Model Review & Inline Fix (Codex)
As each Claude worker completes, immediately run Codex (`gpt-6.3-astra`, `high`) directly inside that worker's staging workspace using [references/codex-review-prompt.md](./references/codex-review-prompt.md):
- Verify 100% contract coverage against the blueprint.
- Hunt for **real business-flow breaks, edge-case bugs, state corruption, and contract mismatches**.
- **Reject** security theater, speculative defensive layers, unnecessary abstractions, and low-probability hypothetical guards.
- Fix small/medium bugs directly in place and re-run that slice's tests until 100% green.

### Stage 4 — Merge, Wire & Full Regression Gates
1. Copy verified files from reviewed staging workspaces into the main repository and merge Codex worktrees.
2. Complete cross-file runtime wiring (Coordinator directly or via targeted Codex runs).
3. Run the repository's **full** verification suite (`typecheck`, `build`, full unit tests, full E2E suite, linters, and any guardrail scripts).
4. If any test fails, diagnose the root cause, apply the minimal fix (never loosen assertions or delete tests), and re-run the full gate suite until 100% green.

### Stage 5 — Cleanup, Public-Repo Privacy Audit & Commit
1. Run `swarm_ops.py cleanup` to remove all `/private/tmp/mcs-*` directories, `.sb` profiles, and temporary worktrees/branches.
2. Run `swarm_ops.py audit --git-staged <repo>` (and `git diff --check`) to ensure zero local paths, emails, tokens, or private data enter commit history.
3. Update `CHANGELOG.md` (if maintained by the repo) and create a clean, accurate commit describing what actually changed. Do not push unless the user asks.

### Stage 6 — Optional Live DB Migration, Real API Verification & Rollout
Run only when the project has a live database/service and the user requested deployment. Follow [references/release-checklist.md](./references/release-checklist.md):
1. Take an online consistent DB backup (`0o600` + `PRAGMA quick_check` or DB-native check) before touching schema.
2. Execute idempotent additive schema migration and assert existing core table row counts are untouched (never print private row content).
3. Rebuild linked runtime artifacts and cleanly reload/restart the live service.
4. Verify live HTTP/RPC endpoints (read-only / dry-run first), check startup error logs, and run a non-destructive real API probe if available.

---

## Error Handling & Concurrency

- **Audit failure**: Always fail-closed; never bypass or ignore hits.
- **Claude failure / timeout / quota exhaustion**: Inspect captured stdout/stderr log, report clearly, and either narrow/retry once or route the slice to Codex; never silently drop requirements.
- **Codex architectural escalation**: If Codex identifies a genuine cross-slice contract conflict instead of a local bug, resolve the interface at the Coordinator level before merging.
- **Dirty pre-existing untracked files in repo**: Leave untouched and unstaged when committing.

---

## Common Mistakes

1. **Forgetting `PATH` in non-interactive shells**: Always prepend the expected Node/toolchain bin directories before invoking `codex`, `npm`, or `node --test`.
2. **Copying real `package.json` or lockfiles into Claude staging**: Real manifests often contain private project names, scripts, or channel dependencies that fail desensitization audits. Always synthesize a minimal neutral stub via `--minimal-pkg-name`.
3. **Writing bloated "safety boundary" preambles into Claude prompts**: Mentioning forbidden databases or regions inside the prompt itself creates gratuitous leaks and degrades focus. Enforce boundaries via filesystem isolation (`stage` + `seat`), not prose lectures.
4. **Letting reviewers pile on defensive bloat**: Always pass the explicit pragmatic review rule to Codex so reviews fix real broken flows instead of adding speculative checks.
5. **Testing standalone files against unbuilt `lib/` paths**: When a repo bundles with esbuild/tsup rather than emitting per-file `lib/*.js`, make standalone unit tests match the repo's existing test harness convention.
