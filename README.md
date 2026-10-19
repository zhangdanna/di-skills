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
│   ├── new-skill.py              # 从模板生成新 skill
│   └── validate-skills.py        # skill 规范校验脚本
├── docs/
│   └── skill-authoring-guide.md  # 技能编写规范（含行业出处）
├── UI规范走查.md                  # UI 规范走查原始清单（前端规范源文档）
├── requirements.txt              # 校验脚本依赖（pyyaml）
└── README.md
```

## 已有 Skill

| Skill | 说明 |
|-------|------|
| **ai-ui-review** | 对前端页面/组件执行 UI 规范走查，按文案/数值/表单/布局/交互/兼容/容错/国际化逐项检查，输出结构化走查报告 |
| **backup-private-npm-packages** | 备份即将停更的私有 npm scope 包（如 `@bairong`）：从 Git 导出对应版本源码、从 `node_modules` 打 tarball、生成 manifest 与 backup.md，产出源码 + tarball 双层离线备份 |
| **fund-advisor** | 对基金/理财标的做买入·持有·卖出投研分析，结合国际形势、行业景气、基金基本面，给出带置信度/理由/风险/止盈止损的倾向结论（仅供参考，不构成投资建议） |
| **feature-by-reference** | 参考现有模块/需求快速开发结构相似的新需求（PC 端）：分析参考模块结构、按项目约定生成文件与路由、适配接口/字段/交互差异，完成后可选转交组件提取重构 |
| **refactor-extract** | 对项目/模块做组件提取、工具函数封装与通用逻辑（Hooks）抽象，提取前先出方案供确认；可独立使用，也是 feature-by-reference 的重构子能力 |
| **project-onboarding** | 通读仓库并生成/合并根目录 AGENTS.md（技术栈、目录与命名约定、编码规范、组件库、功能模块地图、构建与测试），让 AI 与新人快速建立项目上下文 |
| **readme-bilingual** | 为仓库生成/补全中英双语 README（英文 `README.md` + 中文 `README.zh-CN.md`，互链），命令自真实配置实证，简洁上手向 |
| **change-plan** | 针对新需求产出可评审实施方案：需求理解、执行步骤、改动文件、输出内容、影响范围、测试建议与待确认项；只出方案不改代码 |
| **project-kickoff** | 一条龙编排：先出 AGENTS.md + 双语 README 建立上下文，再针对需求出方案；可只做其中一步（转对应子 skill） |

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

Cursor 要求 skill 位于 `skills/<skill-name>/SKILL.md`（**直接子目录**）。以下三种安装方式任选其一：

**A — 复制（简单，无需权限；改源码后需重新复制）**

```bash
# macOS / Linux — 复制单个 skill
cp -r di-skills/skills/ai-ui-review ~/.cursor/skills/ai-ui-review
```
```powershell
# Windows PowerShell — 复制单个 skill
Copy-Item -Recurse -Force ".\di-skills\skills\ai-ui-review" "$env:USERPROFILE\.cursor\skills\ai-ui-review"
```

**B — 整目录链接（Cursor 推荐，新增 skill 自动出现）**

把工具的 `skills/` 目录整体指向本仓库的 `skills/`，与 Claude Code 插件方式一样：**在 `di-skills/skills/` 下新建 skill 后，无需再逐个安装**。

```bash
# macOS / Linux — 若 ~/.cursor/skills 已存在，先备份或清空
rm -rf ~/.cursor/skills
ln -s "$(pwd)/di-skills/skills" ~/.cursor/skills
```
```powershell
# Windows — 若 %USERPROFILE%\.cursor\skills 已存在，先删除
Remove-Item -Recurse -Force "$env:USERPROFILE\.cursor\skills"
cmd /c mklink /J "%USERPROFILE%\.cursor\skills" "<仓库绝对路径>\di-skills\skills"

eg:
Remove-Item "C:\Users\xxx\.cursor\skills" -Recurse -Force
cmd /c mklink /J "C:\Users\xxx\.cursor\skills" "d:\working\xxx\di-skills\skills"
```

> **注意**：整目录链接后，`~/.cursor/skills/` 仅包含本仓库 skill；若还需混放其他来源的 skill，改用下面的 **C — 逐个链接**。

**C — 逐个 skill 链接（单一数据源；每新增 skill 需再建一条链接）**

```bash
# macOS / Linux
ln -s "$(pwd)/di-skills/skills/ai-ui-review" ~/.cursor/skills/ai-ui-review
```
```powershell
# Windows 目录联接（免管理员权限）
cmd /c mklink /J "%USERPROFILE%\.cursor\skills\ai-ui-review" "<仓库绝对路径>\di-skills\skills\ai-ui-review"
```

> 装到**全局目录**时，任何项目都能用，且不会在目标项目里留下任何文件。  
> **生效时机**：链接方式下改已有 skill 内容即时反映；**新增 skill** 在文件系统上立即可见，Cursor 需**完全退出并重启**后才会重新扫描（仅新开对话不够）。

### 第 3 步：让 Agent 发现 skill

安装或新增 skill 后，**完全退出 Cursor 再重新打开**（Cursor 在启动时扫描 `~/.cursor/skills/`）。  
可在侧边栏 **Customize → Skills** 确认 skill 是否已被发现。

**斜杠命令 `/skill-name` 找不到？**

1. 确认在 **Agent** 模式（非普通 Chat），输入 `/` 后搜索 skill 名称（如 `fund-advisor`）。
2. 确认 **完全重启 Cursor**（Reload Window 不够），不是只新开对话。
3. 确认 `~/.cursor/skills/<skill-name>/SKILL.md` 存在（整目录链接时用 `Get-ChildItem ~/.cursor/skills` 检查）。
4. 设了 `disable-model-invocation: true` 的 skill 只能通过 `/skill-name` 显式调用，不会自动触发——这是预期行为。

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
用方式 B / C（链接）安装时更新即时生效；用方式 A（复制）需重新复制一次。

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
2. 用脚本从模板生成（推荐）：

```bash
python scripts/new-skill.py new-page-by-copy
python scripts/new-skill.py my-skill --title "My Skill"   # --title 仅改正文标题，不改 skill 名
python scripts/new-skill.py my-skill --argument-hint "<目标> [选项]"
python scripts/new-skill.py my-skill --manual-only   # 仅允许 /my-skill 显式调用
```

> skill 名称 = 第一个参数（目录名、frontmatter `name`、斜杠命令 `/name` 均来自它）。`--title` 只改 SKILL.md 里的 `# 标题`。

脚本会自动填入 `name`、斜杠命令 `/my-skill`、`argument-hint` 等；生成后替换 SKILL.md 里剩余的 `{{...}}` 占位内容。

3. 细节放 `references/`、脚本放 `scripts/`、输出资源放 `assets/`。
4. 运行 `python scripts/validate-skills.py --skill <skill-name>` 校验。
5. 若已链接到 `~/.cursor/skills/`，**完全重启 Cursor** 后新 skill 才会出现在 `/` 菜单。

## 参考

- [Agent Skills 规范](https://agentskills.io)
- 编写规范详见 [`docs/skill-authoring-guide.md`](docs/skill-authoring-guide.md)
