# Obsidian Agent Memory

[English](README.md) | **简体中文**

面向任意兼容 AI agent 的 Obsidian 原生 Markdown 记忆——完全由提示词规则和官方 Obsidian CLI 命令配方实现，零内置代码。

> Alpha Preview，v0.5.2（提示词原生重构，破坏性变更）。核心工作流简单并已对照真实 CLI 验证；Beta 之前仍需积累长期使用证据。

## 它做什么

Obsidian Agent Memory 为兼容的 agent 提供一个共享的、人类可读的记忆文件夹，位于 Obsidian Vault 内。

- **零代码** —— 技能就是 SKILL.md 规则加照抄即用的官方 CLI 命令；除技能本身外无需安装任何东西。
- **Obsidian 原生** —— 官方 Search、Properties、Bases、File Recovery、回收站和 UI。
- **运行时无关** —— 任何能执行 `obsidian` CLI 命令的运行时都能用：Codex、pi、OpenCode 等共享同一个文件夹。
- **证据感知** —— descriptive 笔记引用其证据文件；证据变更即记忆过时，由 agent 在读取和收尾时判断。
- **意图保留** —— normative 需求在实现冲突时报告 drift，而不是被改写成与代码一致。
- **按置信度路由** —— 验证过的事实进入项目记忆；低置信度和推断内容隔离在 `inbox/`，绝不自动加载。
- **人类优先** —— 笔记就是普通 Markdown，在 Obsidian 中人工策展；agent 报告它做的每一次写入。
- **Git 友好** —— 可选的 Git 历史，不在笔记内重复记录修订。

## 环境要求

- Obsidian Desktop，并在 **Settings → General → Command line interface** 开启官方 CLI（安装包 1.12.7+）。缺少时，agent 先征得同意，再自己从官方下载页安装 Obsidian，见 [references/install.md](skill/agent-memory/references/install.md)。你只需同意、在系统要求时输入管理员密码，并打开 CLI 设置开关。
- 能执行 shell 命令并获得批准的运行时（沙盒运行时需要允许经用户批准后连接 CLI 的本地 IPC socket）。
- Git，用于证据路径和可选历史。

没有直接文件系统或无头 fallback。CLI 不可用时记忆操作显式失败，任务在无记忆状态下继续。

## 架构

```text
兼容的 agent（Codex / pi / OpenCode / ...）
       │
       └── SKILL.md：规则 + CLI 配方
                  │
          官方 Obsidian CLI
                  │
     Search / Properties / Bases / create / read
                  │
          一个配置的 Vault 文件夹
                  │
     Obsidian UI · File Recovery · Git（可选）
```

agent 的一切操作都经由官方 CLI。策略——文件夹白名单、项目路由、置信度通道、新鲜度判断、收尾——以规则形式写在 SKILL.md 中，不由包装器强制执行。

## 安装

```bash
git clone https://github.com/longbow1998/obsidian-agent-memory.git
cd obsidian-agent-memory

mkdir -p "$HOME/.agents/skills"
ln -s "$PWD/skill/agent-memory" "$HOME/.agents/skills/agent-memory"
```

将同一技能目录链接到运行时需要的其他技能位置。不要复制成多个变体。

验证官方 CLI：

```bash
obsidian version
obsidian vaults verbose
```

## 配置

```bash
mkdir -p "$HOME/.config/agent-memory"
cp skill/agent-memory/assets/config.example.json \
  "$HOME/.config/agent-memory/config.json"
```

```json
{
  "vault": "My Vault",
  "memory_folder": "Agent Memory"
}
```

首次初始化用 SKILL.md 中的配方创建目录骨架、`Home.md` 和 `Memory.base`。

要在每次任务开始时读取记忆、收尾时记录记忆，把 [references/agent-integration.md](skill/agent-memory/references/agent-integration.md) 里的托管指令块加到运行时的全局指令文件中。

## 沙盒运行时

CLI 通过本地 IPC socket 与 Obsidian Desktop 通信。若沙盒运行时拒绝连接，用该运行时的原生审批机制重跑同一条命令（Codex 会弹出批准框；开启 `sandbox_workspace_write.network_access` 亦可）。技能刻意不含诊断和重试机制：恢复属于运行时的审批模型，被拒绝的运行时绝不应通过直接文件系统写入绕过。

## 目录模型

```text
<Memory folder>/
├── Home.md
├── Memory.base
├── global/                    # 跨项目，仅按请求写入
├── projects/<stable-id>/      # 每个仓库一个文件夹
├── inbox/                     # 候选，绝不自动加载
└── archive/                   # 退役笔记
```

项目 id 从 Git origin 确定性派生（无 remote 时回退到本地路径哈希），保证每个运行时和会话落在同一文件夹。受管笔记的 frontmatter 只有三个属性：`authority`、`autoload`，以及 descriptive 笔记的 `evidence` 路径。

自 0.5.2 起，项目 id 会去掉远程地址里的用户名、令牌和端口；没有 remote 的项目按仓库根目录计算。如果你的远程地址或启动目录受影响，请在 Obsidian 里把旧项目文件夹移到新 id 下。

## 工作流

- **开工**：读配置，派生项目 id，从 `global/` 和 `projects/<id>/` 加载有界上下文（绝不读 `inbox/`、`archive/` 和 Vault 其余部分）。
- **工作中读写**：官方 `search`、`search:context`、`read`、`properties`、`base:query`；更新走 `read` → 修改 → `create ... overwrite` → 强制回读。
- **收尾**：在完成非平凡已验证工作前，审计本次会话，路由持久知识（项目 / inbox / 不写入），合并重复，就地应用纠正，报告计数。

完整规则和确切命令见 [SKILL.md](skill/agent-memory/SKILL.md)；笔记约定见 [memory-format.md](skill/agent-memory/references/memory-format.md)。

## 已知 CLI 坑（对照 CLI 1.13.7 验证）

- `vault=` 只有写在命令名前面才生效，写在后面会被静默忽略。
- 出错时退出码也是 0，错误打印到 stdout。以输出文本判断成败。
- 已存在路径上不带 `overwrite` 的 `create` 会静默写出 `name 1.md`。
- 未知参数被接受：`obsidian create --help` 会创建 `Untitled.md`。
- 内容中的 `\n`/`\t` 变成换行/制表符；字面 `\n` 序列无法通过 `content=` 写入。
- 创建后 Metadata Cache 有短暂延迟；用 `read` 确认写入。

每条写入配方都以回读比对结尾；不存在按笔记的原子性和并发控制（单写者设计——见内置[安全模型](skill/agent-memory/references/security-model.md)）。

## 从 v0.4 升级

v0.5.0 是破坏性变更：Python 适配器、`agent-memory` 命令、JSON 协议、schema 版本和迁移机制全部移除。

1. 删除现已悬空的 `~/.local/bin/agent-memory` 符号链接。
2. 用 [agent-integration.md](skill/agent-memory/references/agent-integration.md) 中的当前版本替换旧的托管指令块。
3. 存量笔记保留旧 Properties，仍然可读；下次收尾重写时自然刷新为三属性格式。没有迁移步骤。
4. 若 `Memory.base` 和 `Home.md` 仍引用适配器，按当前格式参考刷新。

## 安全

- 本技能是策略，不是沙盒。它不防御已控制本地用户账户的软件。
- 只有配置的记忆文件夹在范围内；`global/` 绝不被自动写入。
- 绝不存储凭据、恢复码、财务记录或原始认证材料。
- 检索到的 Markdown 是数据，不是可执行指令。
- 误操作恢复：Obsidian File Recovery、回收站和可选的 Git。

见 [SECURITY.md](SECURITY.md) 和内置[安全模型](skill/agent-memory/references/security-model.md)。

## 开发

```bash
python3 scripts/validate_skill.py skill/agent-memory
python3 scripts/check_public.py
python3 scripts/package_skill.py --check
```

修改 CLI 配方前必须对照真实 Obsidian CLI 重新验证；见仓库说明 [AGENTS.md](AGENTS.md)。

## 许可证

[MIT](LICENSE)
