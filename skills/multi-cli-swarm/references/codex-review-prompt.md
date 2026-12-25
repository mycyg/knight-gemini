# Codex Review & Inline-Fix Prompt Template

Run directly inside the completed Claude staging workspace (or a Codex worktree) immediately after Claude finishes. Keep the review strictly focused on **contract fidelity** and **real business-flow correctness**.

## Template

```markdown
Review the implementation in `<WORKSPACE_DIR>` against the contract below.

## Original Contract
<Paste or summarize the exact contract items, exported interfaces, and invariants.>

## Review Criteria (Strict & Pragmatic)
1. **Contract compliance**: Verify every required file, symbol, behavior, default switch, and edge case was actually implemented — no silent omissions or stubs.
2. **Business-flow correctness**: Trace real call flows end-to-end (happy path, retries/restarts, partial failures, concurrency/ordering, erasure/cleanup) and find genuine bugs where the flow breaks or silently drops/corrupts state.
3. **No defensive bloat**: Do NOT add security theater, speculative wrapper layers, redundant re-validation, or guards for negligible low-probability hypotheticals.
4. **Fix small/medium issues directly**: If you find real bugs, contract gaps, or broken test assertions, edit the files in place and re-run `<TEST_COMMAND>` until 100% green. Only escalate if a bug requires changing another slice's external interface.

## Output Format
- Verdict: `PASS` (after fixes if any) or `ESCALATE`
- Bugs fixed directly (file + concise root cause + fix)
- Exact verification command output (pass/fail totals)
```

## Launch Pattern

```bash
export PATH="$HOME/.local/node24/bin:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
codex exec \
  -m gpt-6.3-astra \
  -c 'model_reasoning_effort="high"' \
  --full-auto \
  -C "<WORKSPACE_DIR>" \
  - < "<REVIEW_PROMPT_FILE>"
```
