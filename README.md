<div align="center">

<img src="assets/knight-gemini-banner.jpg" alt="骑士 Gemini — AGY (Gemini) 统筹、Codex 审查与敏感实现、Claude 沙箱并行开发" width="100%" />

# 骑士 Gemini（Knight Gemini）

**各取所长的多 CLI 协作 Skill（`multi-cli-swarm`）：AGY 管架构统筹，Claude 隔离并行写模块，Codex 补细节与审业务流**

[![License: MIT](https://img.shields.io/badge/License-MIT-38bdf8?style=flat-square)](LICENSE)
[![Skill: multi-cli-swarm](https://img.shields.io/badge/Skill-multi--cli--swarm-6366f1?style=flat-square)](skills/multi-cli-swarm/SKILL.md)
[![Claude](https://img.shields.io/badge/Claude-opus--5--6%20ultracode-ea580c?style=flat-square)](#各取所长角色分工)
[![Codex](https://img.shields.io/badge/Codex-gpt--6.3--astra%20high-10b981?style=flat-square)](#各取所长角色分工)

</div>

---

## 为什么做这个 Skill

平时写大一点的迭代，单独用哪一家都有明显短板：

- **Antigravity / Gemini**：全局视野和架构拆解很强，但让它一个人从头写到尾，具体执行细节容易差点味儿。
- **Claude CLI**：写独立模块快、思路灵活，但有两个现实痛点——**① 爱封号**（对国内地区/平台/企业/IP/本地路径很敏感，不能直接碰真实业务库），**② 容易丢三落四**，经常漏掉状态边界或收尾细节。
- **Codex CLI**：查边界 Bug、补细节、做业务流兜底非常稳，也没有地区风控顾虑；但**不给约束就喜欢过度防御**，动不动堆一堆低概率兜底和多余抽象，把简单代码写肿。

**骑士 Gemini** 做的事情很简单——把三者拆成流水线，**只让每个模型干它最顺手的活，并用硬规则把短板锁死**。

---

## 各取所长：角色分工

| 角色 | 默认配置 | 负责什么 | 怎么治它的毛病 |
|---|---|---|---|
| **AGY / Gemini**（主统筹） | 当前主会话 Agent | 架构设计、按敏感度拆 Wave、打包隔离环境、汇总合并、全量回归门禁、提交与可选上线迁移 | 不让它硬写大段重复业务代码，专注统筹、接口对齐与最终验收 |
| **Claude CLI**（并行主力） | `claude-opus-5-6 --effort ultracode` | 多路并行实现纯算法、状态机、独立库、UI 组件与单元测试 | 绝不进主仓；切白名单临时目录 + macOS `sandbox-exec` + `TZ=UTC` + 发射前零泄漏扫描，**写完绝不直接合** |
| **Codex CLI**（审查 + 敏感模块） | `gpt-6.3-astra` (`high`) | ① 逐路审查 Claude 产出并直接修边界 Bug；② 在独立 `git worktree` 直接写敏感/私域模块及主仓深度接线 | Prompt 明确卡死：**只看需求落全没、业务流断没断，禁止堆砌防御性代码和低概率安全戏码，小 Bug 直接就地改好跑绿单测** |

> 实际跑下来的一次参考记录：一场 59 文件 / `+10,775` 行的全栈升级中，5 路 Claude 并行实现核心模块，Codex 逐路审查直接拦下并就地修掉 29 个真实边界问题（未引入防御性废话），最终合并一次跑通 3,595+ 单元测试与 17 套 E2E，并由主统筹完成数据库在线备份迁移与实网验收。

---

## 6 步工作流

```mermaid
flowchart LR
  S0["0. 架构拆解与分流\n(AGY / Gemini)"] --> S1["1. 隔离打包与脱敏扫描\n(swarm_ops.py)"]
  S1 -->|"0 违规放行"| S2A["2a. 非敏感模块并行实现\n(Claude ultracode · Seatbelt)"]
  S0 -->|"敏感/私域绕开 Claude"| S2B["2b. 敏感模块与接线\n(Codex high · git worktree)"]
  S2A --> S3["3. 业务流审查与就地微修\n(Codex high · 拒堆防御)"]
  S3 --> S4["4. 合并接线与全量回归\n(typecheck / 单测 / E2E)"]
  S2B --> S4
  S4 --> S5["5. 清理、隐私审计与提交\n(CHANGELOG + commit)"]
  S5 --> S6["6. 可选：备份迁移与上线\n(在线备份 / 实网 API 检查)"]
```

---

## 安装与使用

仓库包含标准 Agent Skill 包 [skills/multi-cli-swarm/](skills/multi-cli-swarm/)，配套脚本仅依赖 Python 3 标准库，无需 `pip install`。

### 安装到本机全局（推荐，不污染业务仓库）

```bash
git clone https://github.com/mycyg/knight-gemini.git /tmp/knight-gemini
mkdir -p ~/.agents/skills
cp -R /tmp/knight-gemini/skills/multi-cli-swarm ~/.agents/skills/multi-cli-swarm
rm -rf /tmp/knight-gemini
```

> Antigravity、Codex、OpenCode 等支持 `~/.agents/skills/` 自动发现的客户端开箱即用；若环境使用 `~/.gemini/config/skills/`，复制到该目录即可。

### 触发方式

在任意项目对话中直接说明要走这套流程，例如：

> 用 `multi-cli-swarm` 方式推进这个需求：你来拆解统筹，非敏感模块交给 Claude 并行写（做好隔离和地区脱敏），每路写完让 Codex 审查业务流并顺手修小 Bug（别堆防御代码），敏感模块直接走 Codex，最后合并跑全量测试并提交。

模型名、档位、并发数以及是否执行第 6 步（迁移与上线）均可在单次对话中按需覆盖。

---

## 对 Claude 的隔离与地区脱敏

默认对进入 **Claude 线** 的任务全部开启（Codex 线零开销）：

1. **路由分流**：涉及微信/飞书/钉钉/支付宝/国内厂商 API/本地私域数据库与凭据的模块，直接走 Codex，不进 Claude 工作区也不出现在 Claude Prompt 里。
2. **内容脱敏**：Claude Prompt 使用中性英文技术契约；自动合成最小中性 `package.json`；发射前自动拦截：
   - 真实公网与私网 IPv4（仅放行回环 `127.0.0.1`、`0.0.0.0` 及 RFC 5737 示例段 `192.0.2.x` / `198.51.100.x` / `203.0.113.x`）；
   - 国内企业名及监管自指（`ICP备案`、`统一社会信用代码`、`等保`等）；
   - `.cn` 域名及常见国内网站、云端点与镜像域名（`qq.com`、`zhihu.com`、`csdn.net`、`gitee.com`、`npmmirror.com`、`aliyuncs.com` 等）；
   - 中国时区/地区/城市、`+86` 手机号、18 位带校验位身份证号、宿主机 `/Users/...` 路径；
   - 不在 Prompt 里写「不要读取微信/中文库」之类画蛇添足的声明（边界靠沙箱执行，不靠嘴说）。
3. **运行环境中性化**：启动 Claude 强制覆盖 `LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC`，并追加 `--setting-sources user` 避免加载含本地路径或中文说明的项目级 `.claude/` 配置。
4. **文件系统隔离**：通过 macOS `sandbox-exec` 阻断真实仓库的 `data/`、`backups/`、`~/Library/Containers` 与 `~/.claude/{history.jsonl,plans,sessions,projects}`。
5. **发射前 fail-closed 扫描**：任何 1 条命中即返回非 0 退出码，修干净复扫通过前不发射。

---

## `swarm_ops.py` 辅助脚本

位于 [skills/multi-cli-swarm/scripts/swarm_ops.py](skills/multi-cli-swarm/scripts/swarm_ops.py)，所有详细扫描结果以 JSON 写入 `--output` 文件，终端只输出一行摘要：

```bash
OPS=~/.agents/skills/multi-cli-swarm/scripts/swarm_ops.py

# 1. 创建白名单隔离目录（自动跳过 .git / data / backups / .env / *.sqlite*，生成中性 package.json）
python3 "$OPS" stage \
  --repo /path/to/repo \
  --dest /private/tmp/mcs-run1-workerA \
  --include src/utils.ts src/types.ts \
  --minimal-pkg-name worker-a \
  --output /private/tmp/mcs-run1-stage.json

# 2. 生成 macOS Seatbelt 沙箱配置
python3 "$OPS" seat \
  --workspace /private/tmp/mcs-run1-workerA \
  --deny-path /path/to/repo/data /path/to/repo/backups \
  --out-sb /private/tmp/mcs-run1.sb \
  --output /private/tmp/mcs-run1-seat.json

# 3. 发射前 fail-closed 脱敏与隐私扫描
python3 "$OPS" audit \
  --target /private/tmp/mcs-run1-workerA /private/tmp/mcs-run1-promptA.txt \
  --cn-desensitize \
  --output /private/tmp/mcs-run1-audit.json

# 4. 合并后清理临时目录、.sb 文件与 git worktree
python3 "$OPS" cleanup \
  --path /private/tmp/mcs-run1-workerA /private/tmp/mcs-run1.sb \
  --repo /path/to/repo \
  --worktree /private/tmp/mcs-run1-wt-sensitive \
  --branch mcs-run1-sensitive \
  --output /private/tmp/mcs-run1-cleanup.json
```

---

## 目录结构

```text
knight-gemini/
├── README.md
├── LICENSE                                         # MIT
├── assets/
│   └── knight-gemini-banner.jpg
└── skills/
    └── multi-cli-swarm/
        ├── SKILL.md                                # 6 步协作协议、默认配置、地区脱敏与回归门禁
        ├── scripts/
        │   └── swarm_ops.py                        # Python 3 标准库 CLI（stage / seat / audit / cleanup）
        └── references/
            ├── claude-worker-prompt.md             # Claude 中性英文契约模板与 Seatbelt 启动命令
            ├── codex-review-prompt.md              # Codex 务实业务流审查与就地修正模板
            └── release-checklist.md                # 隐私门禁、CHANGELOG 与可选迁移上线清单
```

---

## 适用边界

- **1～2 个文件的小改动**：直接单 Agent 改完更快，没必要走多 CLI 流水线。
- **不需要外部 CLI 或强隐私隔离**：用 Antigravity 原生 `/swarm` 或 `run-workflow` 即可。

---

## License

[MIT](LICENSE)
