<div align="center">

<img src="assets/knight-gemini-banner.jpg" alt="骑士 Gemini 娘 — 左脚踩白色大翼龙（Codex / GPT 娘），右脚踩水晶沙箱里的陶土大螃蟹（Claude 娘）" width="100%" />

<sub><em>⚔️ 骑士 Gemini 娘统筹全局 · 🐉 GPT 娘骑白色大翼龙审片补刀 · 🦀 水晶沙箱玻璃球里的 Claude 娘与红螃蟹狂敲纯代码</em></sub>

# ⚔️ 骑士 Gemini（Knight Gemini）

### 左脚踩龙（Codex），右脚踩蟹（Claude）的多 CLI 蜂群交付兵法

[![License: MIT](https://img.shields.io/badge/License-MIT-38bdf8?style=flat-square)](LICENSE)
[![Skill: multi-cli-swarm](https://img.shields.io/badge/Agent%20Skill-multi--cli--swarm-6366f1?style=flat-square)](skills/multi-cli-swarm/SKILL.md)
[![Dragon: Codex](https://img.shields.io/badge/🐉%20Dragon-Codex%20gpt--6.3--astra%20high-10b981?style=flat-square)](#三巨头人设与分工)
[![Crab: Claude](https://img.shields.io/badge/🦀%20Crab-Claude%20opus--5--6%20ultracode-ea580c?style=flat-square)](#五层螃蟹防爆缸地区与隐私脱敏)
[![Sandbox: Seatbelt](https://img.shields.io/badge/🔒%20Sandbox-macOS%20Seatbelt%20%2B%20Zero--Leak%20Audit-f59e0b?style=flat-square)](#swarm_opspy-消毒四件套)

</div>

---

## 为什么非得一边骑龙，一边骑螃蟹？

写大型迭代时，每个开发者早晚都会陷入哲学困境：

- **自己一个人（单 Agent）从头写到尾**：上下文越滚越胖，干到第 4 个模块忘了第 1 个模块的接口；
- **全丢给螃蟹（Claude CLI）**：钳子确实快、纯工程与算法模块写得飞起，但性子烈、还特别怕碰到真实数据库和任何能看出居住地的敏感线索（微信、飞书、中企名、国内网站、真实 IP、本地路径、个人 `~/.claude` 历史）——一不小心就翻车；
- **全丢给龙（Codex CLI）**：稳重耐造、审代码一针见血，但一条龙串行写 5 个大模块太慢了，而且如果不立规矩，有些审查员爱堆一堆低概率防御性废话。

于是 **骑士 Gemini** 悟了：

> **小孩子才做选择——骑士选择一字马双坐骑。**
>
> - **⚔️ 骑士 Gemini（主统筹）**：只干最高杠杆的活——看全局、画蓝图、按敏感度切菜、给螃蟹备干净玻璃缸、收口接线、跑全量单测与 E2E、清理提交、以及亲手背锅做数据库在线备份迁移和实网验收上线。
> - **🦀 螃蟹 Claude（`claude-opus-5-6 --effort ultracode`）**：负责**多路并行狂写**纯算法、状态机、UI 账本、独立库等非敏感模块。**绝不让螃蟹进主仓！** 每次发车前必须先用 `swarm_ops.py` 切白名单纯净副本、关进 macOS `sandbox-exec` 水晶玻璃缸、强制 `TZ=UTC` + `LANG=C.UTF-8` + `--setting-sources user`，再过 fail-closed 零泄漏安检，**0 违规才开闸**。
> - **🐉 白龙娘 Codex（`gpt-6.3-astra` `high`）**：坐镇两处咽喉要地：
>   1. **专治螃蟹边角 Bug**：每只螃蟹一交卷，立刻丢给龙审。给龙立的死规矩只有三条——**「看契约齐没齐、看业务流断没断、小 Bug 直接顺手改掉跑绿单测」**，显式禁用安全戏码、防御性堆砌和低概率脑补；
>   2. **敏感私域 & 深水接线**：凡涉及私域渠道、真实 DB、凭据边界或主仓跨文件复杂接线，**完全绕开螃蟹**，直接让龙开独立 `git worktree` 硬刚。

---

## 实战战绩（不是纸上谈兵）

这套兵法刚在一场真实 59 文件 / `+10,775` 行的全栈迭代里打过完整实战：

- **5 只螃蟹并行**异步实现核心压缩、重试预算、Git 影子快照、Python 心智记忆、可观测与前端账本；
- **发射前零泄漏安检**提前拦下真实 `package.json` 和敏感文件名，0 违规放行，全程未碰真实数据库与私域文件半根毫毛；
- **1 条龙逐路交叉审查**，当场揪出并顺手就地修掉 **29 个真实业务边界 Bug**（0 句防御废话），同时直接扛下全部微信/飞书通道与主仓接线；
- **骑士收口**：合并后全量回归捕获 1 个跨模块节拍缩放回归并最小根因修复，最终 **Core 2,352 passed + Host 1,243 passed + E2E 17 套件 196/196 全绿**，顺手完成 3.48 GiB SQLite 在线一致性备份、幂等迁移、服务滚动重启与真机 API 探针验收。

---

## 六步骑龙驯蟹兵法

```mermaid
flowchart LR
  S0["0. 骑士画蓝图\n按敏感度切波次"] --> S1["1. 消毒装缸\nstage + seat + audit"]
  S1 -->|"0 违规放行"| S2A["2a. 螃蟹群并行狂写\nClaude 5.6 ultracode\n🔒 Seatbelt + UTC"]
  S0 -->|"敏感/私域绕开螃蟹"| S2B["2b. 机械龙硬刚\nCodex 6.3 astra high\n(独立 git worktree)"]
  S2A --> S3["3. 龙审 + 就地补刀\nCodex 6.3 astra high\n只查业务流·拒堆防御"]
  S3 --> S4["4. 骑士合拢接线\n全量单测 + E2E 门禁"]
  S2B --> S4
  S4 --> S5["5. 清缸 + 隐私安检\nCHANGELOG + 干净提交"]
  S5 --> S6["6. 可选上线收口\n在线备份·迁移·实网 API"]
```

---

## 30 秒上马（安装 Skill）

仓库内置完整标准 Agent Skill 包：[skills/multi-cli-swarm/](skills/multi-cli-swarm/)，零外部 Python 依赖（纯标准库）。

### 方式 A：安装到本机全局（推荐，所有项目通用，不污染业务仓库）

```bash
git clone https://github.com/mycyg/knight-gemini.git /tmp/knight-gemini
mkdir -p ~/.agents/skills
cp -R /tmp/knight-gemini/skills/multi-cli-swarm ~/.agents/skills/multi-cli-swarm
rm -rf /tmp/knight-gemini
```

> 支持自动发现 `~/.agents/skills/` 的客户端（**Antigravity**、**Codex**、**OpenCode** 等）立即可用；若你的环境使用 `~/.gemini/config/skills/`，复制到该目录即可。

### 方式 B：用完直接召唤骑士

装好后，在任意代码仓库对话里直接说：

> 「按 `multi-cli-swarm`（骑士 Gemini）方式干这票：你统筹拆任务，非敏感模块用 Claude ultracode 隔离脱敏并行写，Codex high 审业务流并顺手修小 Bug，敏感模块直接走 Codex，最后你合并跑全量测试并提交。」

---

## 五层螃蟹防爆缸（地区与隐私脱敏）

默认对所有进 **Claude 线** 的任务强制生效（Codex 线零负担）：

| 防线 | 做什么 | 工具/机制 |
|---|---|---|
| **1. 路由级封杀** | 涉及微信/飞书/钉钉/支付宝/米家/国产模型厂商/真实 DB/凭据的模块，**根本不进 Claude 线** | Stage 0 分流至 Codex `git worktree` |
| **2. 内容与样本脱敏** | 中性英文纯技术契约；自动拦截 **真实公网/内网 IPv4**（仅放行回环与 RFC 5737 示例段 `192.0.2.x` 等）、**中企与监管词**（含 `ICP备案`/`等保`）、**`.cn` 及非 `.cn` 国内网站与镜像**（`qq.com`/`zhihu.com`/`npmmirror.com`/`aliyuncs.com` 等）、**中国时区/城市/+86/18 位校验位身份证**、**本机 `/Users/...` 路径**；严禁在 Prompt 里写画蛇添足的「不要读微信库」免责话术 | `swarm_ops.py stage --minimal-pkg-name` + [claude-worker-prompt.md](skills/multi-cli-swarm/references/claude-worker-prompt.md) |
| **3. 运行环境中性化** | 启动强制覆写 `LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC`，追加 `--setting-sources user` 屏蔽项目级 `.claude/` 配置 | 启动模板硬编码 |
| **4. 物理水晶缸** | macOS `sandbox-exec` 封堵真实 `data/`、`backups/`、`~/Library/Containers` 与 `~/.claude/{history.jsonl,plans,sessions,projects}` | `swarm_ops.py seat` |
| **5. 发射前 fail-closed 安检** | 扫描整个 staging 目录与 Prompt 文件，**有任何 1 条命中即 `exit 1` 阻断发射** | `swarm_ops.py audit --cn-desensitize` |

---

## `swarm_ops.py` 消毒四件套

位于 [skills/multi-cli-swarm/scripts/swarm_ops.py](skills/multi-cli-swarm/scripts/swarm_ops.py)，全部详细 JSON 报告写入 `--output` 文件，终端只打印一行清爽结论：

```bash
OPS=~/.agents/skills/multi-cli-swarm/scripts/swarm_ops.py

# 1. 切一份白名单纯净副本（自动跳过 .git / data / backups / .env / *.sqlite*，合成中性 package.json）
python3 "$OPS" stage \
  --repo /path/to/repo \
  --dest /private/tmp/mcs-run1-crabA \
  --include src/utils.ts src/types.ts \
  --minimal-pkg-name crab-a \
  --output /private/tmp/mcs-run1-stage.json

# 2. 铸造 macOS Seatbelt 水晶玻璃缸
python3 "$OPS" seat \
  --workspace /private/tmp/mcs-run1-crabA \
  --deny-path /path/to/repo/data /path/to/repo/backups \
  --out-sb /private/tmp/mcs-run1.sb \
  --output /private/tmp/mcs-run1-seat.json

# 3. 发射前 fail-closed 脱敏与隐私安检（0 违规才放蟹）
python3 "$OPS" audit \
  --target /private/tmp/mcs-run1-crabA /private/tmp/mcs-run1-promptA.txt \
  --cn-desensitize \
  --output /private/tmp/mcs-run1-audit.json

# 4. 完工砸缸清场（仅允许删除 /tmp 与 /private/tmp 下路径，外加指定 git worktree）
python3 "$OPS" cleanup \
  --path /private/tmp/mcs-run1-crabA /private/tmp/mcs-run1.sb \
  --repo /path/to/repo \
  --worktree /private/tmp/mcs-run1-wt-dragon \
  --branch mcs-run1-dragon \
  --output /private/tmp/mcs-run1-cleanup.json
```

---

## 目录结构

```text
knight-gemini/
├── README.md
├── LICENSE                                         # MIT
├── assets/
│   └── knight-gemini-banner.jpg                    # 骑士 Gemini 娘 × GPT 娘机械龙 × 水晶沙箱 Claude 娘大螃蟹封面
└── skills/
    └── multi-cli-swarm/
        ├── SKILL.md                                # 6 段式交付协议、默认模型、地区脱敏与门禁
        ├── scripts/
        │   └── swarm_ops.py                        # 零依赖 Python 3 隔离/沙箱/脱敏安检/清理 CLI
        └── references/
            ├── claude-worker-prompt.md             # 螃蟹中性英文纯契约模板 + Seatbelt 启动指令
            ├── codex-review-prompt.md              # 龙审务实业务流审查 + 就地补刀模板
            └── release-checklist.md                # 公开仓隐私门禁 + 可选在线备份迁移上线清单
```

---

## 什么时候**别**骑龙骑蟹？

- **改 1～2 个文件的简单活**：骑士亲自上马 30 秒搞定，别杀鸡用牛刀；
- **不需要跨外部 CLI 或强隐私隔离**：直接用 Antigravity 内置 `/swarm` 或 `run-workflow` 更轻快；
- **没有装 `claude` / `codex` CLI**：默认坐骑可随时口头替换成你本机已有的任意模型或档位。

---

## License

[MIT](LICENSE) — 祝你的龙听话、螃蟹不夹手、单测一把绿。
