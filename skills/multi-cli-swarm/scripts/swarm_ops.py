#!/usr/bin/env python3
"""Helper CLI for the multi-cli-swarm skill.

Zero external dependencies (Python 3 stdlib only).
All detailed reports are written to --output <file.json>; stdout stays concise.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Iterable

SKIP_DIR_NAMES = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "data",
    "backups",
    ".dev",
}

SKIP_FILE_SUFFIXES = (
    ".sqlite",
    ".sqlite3",
    ".sqlite3-wal",
    ".sqlite3-shm",
    ".db",
    ".pem",
    ".key",
    ".p12",
    ".pfx",
)

SKIP_FILE_PREFIXES = (".env",)

DEFAULT_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("mac_home_path", re.compile(r"/Users/[A-Za-z0-9._-]+")),
    ("platform_id", re.compile(r"\b(?:oc|ou|on|om|cli)_[a-fA-F0-9]{12,}\b|\bwxid_[A-Za-z0-9_-]{8,}\b")),
    (
        "secret_token",
        re.compile(
            r"\b(?:sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|Bearer\s+[A-Za-z0-9._-]{25,})\b"
        ),
    ),
    (
        "non_example_email",
        re.compile(
            r"(?<![A-Za-z0-9._%+-/])[A-Za-z0-9._%+-]+@"
            r"(?!example\.(?:com|org|net|invalid)\b|[A-Za-z0-9.-]+\.invalid\b|localhost\b)"
            r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b"
        ),
    ),
]

CN_DESENSITIZE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "cn_platform_or_vendor",
        re.compile(
            r"\b(?:wechat|wecom|weixin|xwechat|ilink|feishu|larksuite|dingtalk|dingding|alipay|"
            r"taobao|tmall|pinduoduo|douyin|bilibili|xiaohongshu|weibo|zhihu|gaode|meituan|"
            r"aliyun|qcloud|huaweicloud|volcengine|qichacha|tianyancha|mijia|deepseek|qwen|"
            r"tongyi|kimi|moonshot|zhipu|minimax|hunyuan|doubao|kling)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "cn_enterprise",
        re.compile(
            r"\b(?:ByteDance|Tencent|Alibaba|Ant\s+Group|Huawei|Baidu|JD\.com|Meituan|NetEase|"
            r"Xiaomi|DiDi|Kuaishou|SenseTime|Zhipu|Moonshot|MiniMax|PDD|BYD|DJI|CATL|Hikvision|"
            r"iFlytek|Kingsoft|Ping\s+An|China\s+(?:Mobile|Telecom|Unicom)|SF\s+Express)\b|"
            r"(?:字节跳动|腾讯|阿里巴巴|阿里集团|蚂蚁集团|华为|百度|京东|美团|网易|小米|滴滴|快手|"
            r"商汤|智谱|月之暗面|拼多多|比亚迪|大疆|宁德时代|海康威视|科大讯飞|金山|顺丰|"
            r"国内公司|国内大厂|中国公司|中国企业|央企|国企|民企|国内办公室|国内团队|ICP备案|统一社会信用代码|等保)",
            re.IGNORECASE,
        ),
    ),
    (
        "cn_website_or_domain",
        re.compile(
            r"(?<![A-Za-z0-9-])(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+"
            r"(?:(?:com|net|org|gov|edu|ac|mil)\.)?cn(?=$|[:/?#\s,;'\"\)\]\}>，。；：、]|\.(?:$|\s))|"
            r"\b(?:[A-Za-z0-9-]+\.)*(?:qq|weixin\.qq|163|126|sina|weibo|zhihu|csdn|gitee|jianshu|"
            r"bilibili|douyin|xiaohongshu|baidu|taobao|tmall|jd|pinduoduo|alipay|dingtalk|"
            r"larksuite|aliyun|aliyuncs|myqcloud|huaweicloud|volces|deepseek|npmmirror|cnpmjs|"
            r"klingai)\.(?:com|net|org|im)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "cn_platform_or_region_zh",
        re.compile(
            r"(?:微信|企业微信|企微|飞书|钉钉|支付宝|淘宝|天猫|拼多多|小红书|抖音|公众号|小程序|"
            r"哔哩哔哩|微博|知乎|高德|阿里云|腾讯云|华为云|火山引擎|企查查|天眼查|米家|人民币|"
            r"中国大陆|中国内地|北京时间|中国标准时间|北京|上海|深圳|广州|杭州|成都|南京|武汉|重庆|西安|苏州)"
        ),
    ),
    (
        "cn_locale_or_tz",
        re.compile(r"\b(?:Asia/(?:Shanghai|Chongqing|Harbin|Urumqi)|zh[-_](?:CN|Hans)|UTC\+8|GMT\+8)\b|\+08:00\b"),
    ),
    (
        "cn_region_name",
        re.compile(
            r"\b(?:China|Chinese|PRC|Beijing|Shanghai|Shenzhen|Guangzhou|Hangzhou|Chengdu|Nanjing|Wuhan|Suzhou|Chongqing|Xi'an)\b"
        ),
    ),
    ("cn_mobile_or_currency", re.compile(r"(?<!\d)(?:\+86[-\s]?)1[3-9]\d{9}(?!\d)|\b(?:RMB|CNY)\b")),
]

IPV4_RE = re.compile(r"(?<![\d.vV])(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})(?![\d.])")
CN_RESIDENT_ID_RE = re.compile(
    r"(?<!\d)([1-6]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx])(?!\d)"
)
CN_PROVINCE_CODES = {
    11, 12, 13, 14, 15, 21, 22, 23, 31, 32, 33, 34, 35, 36, 37,
    41, 42, 43, 44, 45, 46, 50, 51, 52, 53, 54, 61, 62, 63, 64, 65,
}
ID_WEIGHTS = (7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2)
ID_CHECKSUM = "10X98765432"


def find_sensitive_ipv4(line: str) -> list[str]:
    found: list[str] = []
    for m in IPV4_RE.finditer(line):
        parts = [m.group(1), m.group(2), m.group(3), m.group(4)]
        if any(len(p) > 1 and p.startswith("0") for p in parts):
            continue
        octets = [int(p) for p in parts]
        if any(o > 255 for o in octets):
            continue
        a, b, c, d = octets
        # Allow loopback, unspecified, and RFC 5737 documentation IPs.
        if a == 127 or (a, b, c, d) == (0, 0, 0, 0):
            continue
        if (a, b, c) in ((192, 0, 2), (198, 51, 100), (203, 0, 113)):
            continue
        found.append(m.group(0))
    return found


def find_valid_cn_resident_ids(line: str) -> list[str]:
    found: list[str] = []
    for m in CN_RESIDENT_ID_RE.finditer(line):
        raw = m.group(1).upper()
        if int(raw[:2]) not in CN_PROVINCE_CODES:
            continue
        total = sum(int(raw[i]) * ID_WEIGHTS[i] for i in range(17))
        if ID_CHECKSUM[total % 11] == raw[17]:
            found.append(raw)
    return found

TEXT_EXTENSIONS_SKIP = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz",
    ".tar", ".woff", ".woff2", ".ttf", ".otf", ".mp3", ".mp4", ".wav", ".pyc",
}


def write_report(output_path: str, payload: dict) -> None:
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def should_skip_rel(rel: Path) -> bool:
    for part in rel.parts:
        if part in SKIP_DIR_NAMES:
            return True
    name = rel.name
    if any(name.startswith(pref) for pref in SKIP_FILE_PREFIXES):
        return True
    if name.endswith(SKIP_FILE_SUFFIXES):
        return True
    return False


def cmd_stage(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    dest = Path(args.dest).resolve()
    if not repo.is_dir():
        raise SystemExit(f"Repository path does not exist: {repo}")
    if dest.exists():
        if not args.overwrite:
            raise SystemExit(f"Destination already exists (pass --overwrite to replace): {dest}")
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)

    copied: list[str] = []
    skipped: list[str] = []

    for item in args.include:
        src = (repo / item).resolve()
        try:
            rel = src.relative_to(repo)
        except ValueError:
            raise SystemExit(f"Include path escapes repo: {item}")
        if not src.exists():
            raise SystemExit(f"Include path not found: {src}")
        if src.is_file():
            if should_skip_rel(rel):
                skipped.append(str(rel))
                continue
            target = dest / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
            copied.append(str(rel))
        else:
            for child in sorted(src.rglob("*")):
                if child.is_dir():
                    continue
                child_rel = child.relative_to(repo)
                if should_skip_rel(child_rel):
                    skipped.append(str(child_rel))
                    continue
                target = dest / child_rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(child, target)
                copied.append(str(child_rel))

    synthesized: list[str] = []
    if args.minimal_pkg_name:
        pkg = {
            "name": args.minimal_pkg_name,
            "private": True,
            "version": "0.0.0",
            "type": args.pkg_type,
        }
        pkg_path = dest / "package.json"
        pkg_path.write_text(json.dumps(pkg, indent=2) + "\n", encoding="utf-8")
        synthesized.append("package.json")

    if args.symlink_node_modules:
        nm_src = Path(args.symlink_node_modules).resolve()
        if not nm_src.is_dir():
            raise SystemExit(f"node_modules path not found: {nm_src}")
        nm_dst = dest / "node_modules"
        if not nm_dst.exists():
            os.symlink(nm_src, nm_dst)
            synthesized.append("node_modules -> symlink")

    report = {
        "ok": True,
        "repo": str(repo),
        "dest": str(dest),
        "copied_count": len(copied),
        "skipped_count": len(skipped),
        "copied": copied,
        "skipped": skipped,
        "synthesized": synthesized,
    }
    write_report(args.output, report)
    print(f"Staged {len(copied)} file(s) -> {dest} (skipped {len(skipped)}). Report: {args.output}")
    return 0


def sb_escape(path: str) -> str:
    return path.replace("\\", "\\\\").replace('"', '\\"')


def expand_variants(raw_path: str) -> list[str]:
    expanded = os.path.expanduser(raw_path)
    p = Path(expanded)
    variants: list[str] = []
    for candidate in (str(p.absolute()), str(p.resolve())):
        if candidate not in variants:
            variants.append(candidate)
    return variants


def is_ancestor(possible_ancestor: str, child: str) -> bool:
    a = Path(possible_ancestor).resolve()
    c = Path(child).resolve()
    return a == c or a in c.parents


def cmd_seat(args: argparse.Namespace) -> int:
    workspace = str(Path(os.path.expanduser(args.workspace)).resolve())
    home = Path.home()

    default_denies = [
        str(home / "Library" / "Containers"),
        str(home / ".claude" / "history.jsonl"),
        str(home / ".claude" / "plans"),
        str(home / ".claude" / "sessions"),
    ]
    if not args.allow_claude_projects:
        default_denies.append(str(home / ".claude" / "projects"))

    raw_denies = list(default_denies) + list(args.deny_path or [])
    deny_rules: list[str] = []
    seen: set[str] = set()

    for raw in raw_denies:
        for variant in expand_variants(raw):
            if is_ancestor(variant, workspace):
                raise SystemExit(
                    f"Refusing to deny ancestor of workspace: deny={variant} workspace={workspace}"
                )
            if variant not in seen:
                seen.add(variant)
                deny_rules.append(variant)

    lines = [
        "(version 1)",
        "(allow default)",
        "; Deny read/write access to sensitive host & project paths",
    ]
    for path in deny_rules:
        esc = sb_escape(path)
        lines.append(f'(deny file-read* file-write* (subpath "{esc}"))')
        lines.append(f'(deny file-read* file-write* (literal "{esc}"))')

    out_sb = Path(args.out_sb).resolve()
    out_sb.parent.mkdir(parents=True, exist_ok=True)
    out_sb.write_text("\n".join(lines) + "\n", encoding="utf-8")

    report = {
        "ok": True,
        "workspace": workspace,
        "profile": str(out_sb),
        "denied_count": len(deny_rules),
        "denied_paths": deny_rules,
    }
    write_report(args.output, report)
    print(f"Seatbelt profile written ({len(deny_rules)} denied path(s)) -> {out_sb}. Report: {args.output}")
    return 0


def iter_audit_files(targets: Iterable[str]) -> list[Path]:
    files: list[Path] = []
    for raw in targets:
        p = Path(os.path.expanduser(raw)).resolve()
        if not p.exists():
            raise SystemExit(f"Audit target not found: {p}")
        if p.is_file():
            files.append(p)
        else:
            for child in sorted(p.rglob("*")):
                if child.is_dir() or child.is_symlink():
                    continue
                if any(part in {".git", "node_modules", ".venv", "__pycache__"} for part in child.parts):
                    continue
                if child.suffix.lower() in TEXT_EXTENSIONS_SKIP:
                    continue
                files.append(child)
    return sorted(set(files))


def scan_text(
    label: str,
    text: str,
    patterns: list[tuple[str, re.Pattern[str]]],
    ascii_only: bool,
    cn_desensitize: bool = False,
) -> list[dict]:
    hits: list[dict] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for rule, rx in patterns:
            for m in rx.finditer(line):
                hits.append({
                    "file": label,
                    "line": lineno,
                    "rule": rule,
                    "match": m.group(0),
                    "snippet": line.strip()[:140],
                })
        if cn_desensitize:
            for ip in find_sensitive_ipv4(line):
                hits.append({
                    "file": label,
                    "line": lineno,
                    "rule": "non_doc_ipv4",
                    "match": ip,
                    "snippet": line.strip()[:140],
                })
            for rid in find_valid_cn_resident_ids(line):
                hits.append({
                    "file": label,
                    "line": lineno,
                    "rule": "cn_resident_id",
                    "match": rid[:6] + "********" + rid[-4:],
                    "snippet": line.strip()[:140],
                })
        if ascii_only:
            non_ascii = re.search(r"[\u4e00-\u9fff]", line)
            if non_ascii:
                hits.append({
                    "file": label,
                    "line": lineno,
                    "rule": "cjk_char",
                    "match": non_ascii.group(0),
                    "snippet": line.strip()[:140],
                })
    return hits


def cmd_audit(args: argparse.Namespace) -> int:
    if not args.target and not args.git_staged:
        raise SystemExit("Provide at least one --target or --git-staged <repo>")

    patterns = list(DEFAULT_PATTERNS)
    if args.cn_desensitize:
        patterns.extend(CN_DESENSITIZE_PATTERNS)
    for idx, term in enumerate(args.extra_term or []):
        patterns.append((f"extra_term_{idx}", re.compile(re.escape(term), re.IGNORECASE)))

    hits: list[dict] = []
    scanned_files = 0

    if args.target:
        for f in iter_audit_files(args.target):
            scanned_files += 1
            try:
                text = f.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            hits.extend(scan_text(str(f), text, patterns, args.ascii_only, args.cn_desensitize))

    if args.git_staged:
        repo = Path(args.git_staged).resolve()
        staged_names = subprocess.check_output(
            ["git", "-C", str(repo), "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
            text=True,
        ).splitlines()
        for rel in staged_names:
            if not rel.strip():
                continue
            if Path(rel).suffix.lower() in TEXT_EXTENSIONS_SKIP:
                continue
            scanned_files += 1
            try:
                blob = subprocess.check_output(
                    ["git", "-C", str(repo), "show", f":{rel}"],
                ).decode("utf-8")
            except (subprocess.CalledProcessError, UnicodeDecodeError):
                continue
            hits.extend(scan_text(f"staged:{rel}", blob, patterns, args.ascii_only, args.cn_desensitize))

    report = {
        "ok": len(hits) == 0,
        "scanned_files": scanned_files,
        "violation_count": len(hits),
        "cn_desensitize": bool(args.cn_desensitize),
        "ascii_only": bool(args.ascii_only),
        "violations": hits,
    }
    write_report(args.output, report)
    if hits:
        print(
            f"AUDIT FAILED: {len(hits)} violation(s) across {scanned_files} file(s). Report: {args.output}",
            file=sys.stderr,
        )
        return 1
    print(f"AUDIT PASSED: 0 violations across {scanned_files} file(s). Report: {args.output}")
    return 0


def is_under_tmp(path: Path) -> bool:
    resolved = path.resolve()
    for root in (Path("/tmp").resolve(), Path("/private/tmp").resolve()):
        if resolved == root or root in resolved.parents:
            return True
    return False


def cmd_cleanup(args: argparse.Namespace) -> int:
    removed_paths: list[str] = []
    removed_worktrees: list[str] = []
    deleted_branches: list[str] = []
    errors: list[str] = []

    for raw in args.path or []:
        p = Path(os.path.expanduser(raw)).resolve()
        if not args.allow_outside_tmp and not is_under_tmp(p):
            errors.append(f"Refused to remove path outside /tmp (pass --allow-outside-tmp): {p}")
            continue
        if not p.exists() and not p.is_symlink():
            continue
        if p.is_dir() and not p.is_symlink():
            shutil.rmtree(p)
        else:
            p.unlink()
        removed_paths.append(str(p))

    if args.worktree or args.branch:
        if not args.repo:
            raise SystemExit("--repo is required when using --worktree or --branch")
        repo = str(Path(args.repo).resolve())
        for wt in args.worktree or []:
            res = subprocess.run(
                ["git", "-C", repo, "worktree", "remove", "--force", wt],
                capture_output=True,
                text=True,
            )
            if res.returncode == 0:
                removed_worktrees.append(wt)
            else:
                errors.append(f"worktree remove {wt}: {res.stderr.strip()}")
        for br in args.branch or []:
            res = subprocess.run(
                ["git", "-C", repo, "branch", "-D", br],
                capture_output=True,
                text=True,
            )
            if res.returncode == 0:
                deleted_branches.append(br)
            else:
                errors.append(f"branch -D {br}: {res.stderr.strip()}")

    report = {
        "ok": len(errors) == 0,
        "removed_paths": removed_paths,
        "removed_worktrees": removed_worktrees,
        "deleted_branches": deleted_branches,
        "errors": errors,
    }
    write_report(args.output, report)
    if errors:
        print(f"Cleanup finished with {len(errors)} error(s). Report: {args.output}", file=sys.stderr)
        return 1
    print(
        f"Cleanup OK: {len(removed_paths)} path(s), {len(removed_worktrees)} worktree(s), "
        f"{len(deleted_branches)} branch(es). Report: {args.output}"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Helper CLI for multi-cli-swarm workflows")
    sub = parser.add_subparsers(dest="command", required=True)

    p_stage = sub.add_parser("stage", help="Create a clean isolated staging workspace")
    p_stage.add_argument("--repo", required=True, help="Source repository root")
    p_stage.add_argument("--dest", required=True, help="Isolated destination directory")
    p_stage.add_argument("--include", nargs="+", required=True, help="Whitelisted relative paths to copy")
    p_stage.add_argument("--minimal-pkg-name", help="Generate a minimal neutral package.json with this name")
    p_stage.add_argument("--pkg-type", default="module", choices=("module", "commonjs"))
    p_stage.add_argument("--symlink-node-modules", help="Optional path to symlink as node_modules")
    p_stage.add_argument("--overwrite", action="store_true", help="Replace existing destination")
    p_stage.add_argument("--output", required=True, help="JSON report output path")
    p_stage.set_defaults(func=cmd_stage)

    p_seat = sub.add_parser("seat", help="Generate a macOS Seatbelt (.sb) isolation profile")
    p_seat.add_argument("--workspace", required=True, help="Allowed staging workspace path")
    p_seat.add_argument("--deny-path", nargs="*", default=[], help="Additional paths to block")
    p_seat.add_argument("--allow-claude-projects", action="store_true", help="Allow ~/.claude/projects for resume")
    p_seat.add_argument("--out-sb", required=True, help="Output .sb profile path")
    p_seat.add_argument("--output", required=True, help="JSON report output path")
    p_seat.set_defaults(func=cmd_seat)

    p_audit = sub.add_parser("audit", help="Fail-closed leak & desensitization scanner")
    p_audit.add_argument("--target", nargs="*", default=[], help="Files or directories to scan")
    p_audit.add_argument("--git-staged", help="Scan staged blobs in this git repository")
    p_audit.add_argument("--cn-desensitize", action="store_true", help="Enable CN platform/vendor/region leak rules")
    p_audit.add_argument("--ascii-only", action="store_true", help="Flag any CJK characters")
    p_audit.add_argument("--extra-term", nargs="*", default=[], help="Additional case-insensitive blocked terms")
    p_audit.add_argument("--output", required=True, help="JSON report output path")
    p_audit.set_defaults(func=cmd_audit)

    p_clean = sub.add_parser("cleanup", help="Remove temporary staging dirs, .sb files, and git worktrees")
    p_clean.add_argument("--path", nargs="*", default=[], help="Temp files or directories to delete")
    p_clean.add_argument("--repo", help="Git repo root for worktree/branch removal")
    p_clean.add_argument("--worktree", nargs="*", default=[], help="Git worktree paths to remove")
    p_clean.add_argument("--branch", nargs="*", default=[], help="Git branches to force-delete")
    p_clean.add_argument("--allow-outside-tmp", action="store_true", help="Allow deleting paths outside /tmp")
    p_clean.add_argument("--output", required=True, help="JSON report output path")
    p_clean.set_defaults(func=cmd_cleanup)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
