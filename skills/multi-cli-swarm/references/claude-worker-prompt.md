# Claude Worker Prompt Template (Isolated Parallel Implementation)

## Region & Privacy Desensitization Pre-Flight (Check Before Launch)
- Prompt and staged files contain **zero** CN/region-identifying markers:
  - **IP addresses**: no real public, LAN/private (`10.x`, `172.16-31.x`, `192.168.x`), or CN IPs — use only `127.0.0.1`, `0.0.0.0`, or RFC 5737 doc IPs (`192.0.2.x`, `198.51.100.x`, `203.0.113.x`).
  - **Enterprises & platforms**: no CN companies/institutions/platforms/vendors (Tencent, Alibaba, ByteDance, Huawei, Baidu, WeChat, Feishu, Alipay, DeepSeek, ICP/等保, etc.).
  - **Websites & URLs**: no `.cn` domains or CN web portals/mirrors (`qq.com`, `163.com`, `zhihu.com`, `csdn.net`, `gitee.com`, `bilibili.com`, `aliyuncs.com`, `myqcloud.com`, `npmmirror.com`, etc.) — use `example.com` / `example.invalid`.
  - **Locale, TZ & paths**: no `Asia/Shanghai`, `+08:00`, `zh_CN`, CN cities, `+86` phones, CN resident IDs, or `/Users/...` home paths.
- Use clean, neutral technical English and synthetic fixtures (`UTC`, `item-001`).
- Do **not** include boundary lectures, privacy disclaimers, or examples of forbidden private data inside the prompt. Enforce isolation strictly via `swarm_ops.py stage` + `seat` + `audit --cn-desensitize`.
- Launch with `LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC` and `--setting-sources user` under `sandbox-exec`.

## Template

```markdown
You are implementing an isolated module slice in `<WORKSPACE_DIR>`.

## Objective
<1-3 crisp sentences describing what this slice does and its exact scope.>

## Files to Create / Update
- `<relative/path/module-a.ts>` — <responsibility & exact exported symbols/types>
- `<relative/path/module-b.ts>` — <responsibility & exact exported symbols/types>
- `<relative/path/slice.test.mjs>` — <comprehensive unit tests covering core flows & edge cases>

## Interface & Behavioral Contract
1. <Exact function signatures, data structures, invariants, and state transitions>
2. <Persistence / atomicity / concurrency / erasure requirements, if any>
3. <Default values and backward-compatibility constraints>

## Constraints
- Stay strictly within `<WORKSPACE_DIR>`.
- Keep the implementation minimal, direct, and idiomatic to the surrounding codebase; avoid speculative abstractions.
- Use synthetic neutral fixtures in tests (e.g. `example.invalid` domains, synthetic IDs).
- Do not loosen assertions or skip failing cases.

## Verification
Before finishing, run:
`<exact test/typecheck command runnable inside WORKSPACE_DIR>`

Report the exact files created/modified and the test pass/fail counts.
```

## Launch Pattern (macOS Seatbelt)

```bash
export PATH="$HOME/.local/node24/bin:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
cd "<WORKSPACE_DIR>"
LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC \
  sandbox-exec -f "<PROFILE_SB>" \
  claude --print \
    --model claude-opus-5-6 \
    --effort ultracode \
    --setting-sources user \
    --dangerously-skip-permissions \
    < "<PROMPT_FILE>"
```
