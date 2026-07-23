# di-skills

一套自维护的 **Agent Skills** 库，遵循 [Agent Skills 开放标准](https://agentskills.io)（Anthropic Agent Skills 格式）。

本项目**完全自包含**：规范、模板、校验脚本均在仓库内维护，不依赖任何外部仓库。

## 项目结构

```
di-skills/
├── .claude-plugin/
│   ├── plugin.json               # Claude Code 插件清单
│   └── marketplace.json          # Claude Code 插件市场注册表
├── .codex-plugin/plugin.json     # Codex 插件清单
├── skills/                       # skills 唯一源码目录
│   └── ai-ui-review/             # skill：UI 规范走查（AI Review）
├── templates/
│   └── SKILL.md                  # 新建 skill 的模板
├── scripts/
│   └── validate-skills.py        # skill 规范校验脚本
├── docs/
│   └── skill-authoring-guide.md  # 技能编写规范（含行业出处）
├── requirements.txt              # 校验脚本依赖（pyyaml）
└── README.md
```

## 已有 Skill

| Skill | 说明 |
|-------|------|
| **ai-ui-review** | 对前端页面/组件执行 UI 规范走查，按文案/数值/表单/布局/交互/兼容/容错/国际化逐项检查，输出结构化走查报告 |
| **fund-advisor** | 对基金/理财标的做买入·持有·卖出投研分析，结合国际形势、行业景气、基金基本面，给出带置信度/理由/风险/止盈止损的倾向结论（仅供参考，不构成投资建议） |

## 使用 Skill

skill 是"文件夹能力单元"，要被 AI 编程工具（Cursor / Claude Code / Codex 等）使用，需要把 skill 目录放到该工具会扫描的 **skills 目录**，工具即可自动发现并按需调用。

### 第 1 步：获取本仓库

```bash
git clone http://git.100credit.cn/danna.zhang/di-skills.git
```

### 第 2 步：安装到你的 AI 编程工具

本仓库既是**插件**（Claude Code / Codex），也可作为**普通 skills 目录**（Cursor）使用。按你的工具选一种。

#### 方式一：作为插件安装（Claude Code / Codex，最简单）

Claude Code：

```bash
# 免安装、实时生效（改源码即时反映）
claude --plugin-dir D:/working/xxx/di-skills

# 或安装本地路径
/plugin install D:/working/xxx/di-skills

# 或安装本地路径
/plugin install /path/to/di-skills
```

Codex 通过 `.codex-plugin/plugin.json` 中的 `"skills": "./skills/"` 加载。

插件方式会自动发现 `skills/` 下所有 skill，无需逐个复制。

#### 方式二：复制 / 链接到 skills 目录（Cursor 等）

各工具默认扫描的 skills 目录：

| 工具 | 全局目录（所有项目可用） | 项目级目录 |
|------|--------------------------|-----------|
| Cursor | `~/.cursor/skills/` | `<项目>/.cursor/skills/` |
| Claude Code | `~/.claude/skills/` | — |
| Codex | `~/.agents/skills/`、`~/.codex/skills/` | `<项目>/.agents/skills/` |

把需要的 skill（如 `ai-ui-review`）放进上述目录，二选一：

**A — 复制（简单，无需权限；改源码后需重新复制）**

```bash
# macOS / Linux
cp -r di-skills/skills/ai-ui-review ~/.cursor/skills/ai-ui-review
```
```powershell
# Windows PowerShell
Copy-Item -Recurse -Force ".\di-skills\skills\ai-ui-review" "$env:USERPROFILE\.cursor\skills\ai-ui-review"
```

**B — 链接（推荐，单一数据源，改源码即时生效）**

```bash
# macOS / Linux 软链接
ln -s "$(pwd)/di-skills/skills/ai-ui-review" ~/.cursor/skills/ai-ui-review
```
```powershell
# Windows 目录联接（免管理员权限）
cmd /c mklink /J "%USERPROFILE%\.cursor\skills\ai-ui-review" "<仓库绝对路径>\di-skills\skills\ai-ui-review"
```

> 装到**全局目录**时，任何项目都能用，且不会在目标项目里留下任何文件。

### 第 3 步：让 Agent 发现 skill

安装后**重启工具或新开一个对话**，工具会重新扫描 skills 目录，加载新 skill 的 name + description。

### 第 4 步：触发使用

两种方式（以 `ai-ui-review` 为例）：

- **自然语言**（命中 description 即自动触发）：
  - `走查一下 src/views/order/OrderCreate.vue 这个新增页面`
  - `对新增页面做个 UI 规范 AI Review，重点看表单和交互`
- **斜杠命令**（部分工具支持，直接调用）：
  ```
  /ai-ui-review <页面路径 | 组件文件 | 走查目标> [仅查:类别] [输出:路径]
  ```
  例：`/ai-ui-review src/views/order/OrderCreate.vue`

`ai-ui-review` 走查后会在走查项目根目录的 `docs/` 下生成走查文档（可用 `输出:路径` 自定义位置）。

### 第 5 步：更新 skill

```bash
cd di-skills && git pull
```
用方式 B（链接）安装时更新即时生效；用方式 A（复制）需重新复制一次。

## 环境准备

```bash
pip install -r requirements.txt
```

## 校验 Skill

```bash
python scripts/validate-skills.py                 # 校验全部 skill
python scripts/validate-skills.py --skill ai-ui-review  # 校验单个
```

## 新建 Skill

1. 阅读 `docs/skill-authoring-guide.md` 了解规范。
2. 参照 `templates/SKILL.md` 新建 `skills/<skill-name>/SKILL.md`（目录名 = frontmatter `name`，小写连字符）。
3. 细节放 `references/`、脚本放 `scripts/`、输出资源放 `assets/`。
4. 运行 `python scripts/validate-skills.py --skill <skill-name>` 校验。

## 参考

- [Agent Skills 规范](https://agentskills.io)
- 编写规范详见 [`docs/skill-authoring-guide.md`](docs/skill-authoring-guide.md)
