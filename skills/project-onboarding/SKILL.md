---
name: project-onboarding
description: >
  通读一个代码仓库并生成/补充根目录 AGENTS.md——面向 AI 与新人快速上手的项目说明书：
  反推技术栈、目录与命名约定、编码规范、组件库/UI 规范、构建与运行方式、功能模块地图，
  产出可被 Cursor / Claude Code / Codex 等工具自动读取的项目上下文文件。当用户说"生成
  AGENTS.md""给这个项目写份 AI 说明 / 项目说明""让 AI 快速了解这个项目""补一份项目上下文 /
  onboarding 文档""新人怎么快速上手这个仓库"时使用。已存在 AGENTS.md 时以合并、补充为主，
  不整体覆盖已有内容。也可用命令 `/project-onboarding [目标目录] [输出:路径]` 直接调用。
  仅产出 AGENTS.md 文档，不改业务代码；写 README 用 readme-bilingual，需求方案用 change-plan。
argument-hint: "[目标目录] [输出:路径]"
---

# Project Onboarding（生成 AGENTS.md）

通读仓库，把散落在配置文件、目录结构与代码里的约定**收敛成一份 AGENTS.md**，让 AI 在改代码前先有正确上下文，让新人不必到处问人就能上手。核心是一句话：**写到文档里的每条结论，都要能指向仓库里的真实出处。**

## 设计模式

- **Generator（主）**：以固定章节模板稳定产出 AGENTS.md。
- **Tool Wrapper（主）**：采集清单、章节粒度、前端增强项放 `references/`，按需加载。
- **Inversion（次）**：目标仓库、输出位置不明时先问清楚，不猜。

## 命令用法

支持斜杠命令直接调用（Cursor Agent 输入 `/` 搜索 `project-onboarding`）：

```
/project-onboarding [目标目录] [输出:路径]
```

- `[目标目录]`：可选，要分析的仓库/子目录；不给则默认当前工作区根目录。
- `[输出:路径]`：可选，AGENTS.md 输出位置；不给则默认仓库根目录 `AGENTS.md`。
- 示例：
  - `/project-onboarding`
  - `/project-onboarding packages/web 输出:docs/AGENTS.md`

无参数直接输入 `/project-onboarding` 时，默认分析当前项目根目录并在根目录输出 AGENTS.md。

## When to Use

- 接手一个陌生仓库，想先自动化产出一份项目上下文/AI 说明书
- 用户说"生成 AGENTS.md""给项目写份 AI 说明""让 AI 快速了解这个项目""新人怎么上手"
- 仓库约定只散落在代码里，需要沉淀成可执行的规范文件

When NOT to use：

- 要写面向人类新开发者的 README → 用 `readme-bilingual`
- 针对某个具体新需求评估改动 → 用 `change-plan`
- 只想审查现有代码是否符合规范、不改文档 → 用走查类技能

## Gotchas

- **每条结论都要有出处**：技术栈来自 `package.json` / `pom.xml` / `go.mod` / `pyproject.toml` 等；目录、路由、请求封装来自真实文件。拿不准的写"待补充/需确认"，**绝不臆造命令、目录或规范**。
- **已有 AGENTS.md 就合并，不覆盖**：保留用户手写的有价值内容，只补充缺失章节；冲突处在交付说明里点出来，不擅自删改。
- **不写业务臆测**：功能模块地图从入口文件、路由表、目录反推；描述"这个模块负责什么"只写能从代码读出的，不脑补产品意图。
- **面向"改代码/加需求"取舍内容**：只留能被执行的约定（怎么建文件、怎么注册路由、怎么发请求、怎么命名），不要罗列与开发无关的噪音。
- **大仓库抓主干**：聚焦入口、路由、公共目录、构建脚本、公共组件/工具，不逐文件罗列；细节指向具体路径而非复制粘贴。
- **前端项目要增强**：识别到 Vue / React（或 Angular 等）时，额外覆盖组件库、状态管理、路由、请求封装、样式方案、构建工具（见 `references/agents-md-guide.md` 第四节）。

## Workflow

复制此清单并跟踪进度：

```text
生成进度：
- [ ] Step 1：Detect（探测项目类型与技术栈）
- [ ] Step 2：Extract（提取目录/命名/编码/构建约定）
- [ ] Step 3：Draft（按模板起草，前端项目做增强）
- [ ] Step 4：Confirm + Write（确认后落盘 AGENTS.md）
- [ ] Step 5：Verify（自检：有出处、可执行、无臆造）
```

### Step 1: Detect（探测项目类型与技术栈）

识别仓库是什么、用什么技术：

- 语言/框架：依赖清单（`package.json`、`requirements.txt`、`pom.xml`、`go.mod`、`Cargo.toml`…）、源码扩展名分布。
- 工程形态：单体 / 多包（workspaces、monorepo）/ 服务端 / 前端 / 库。
- 包管理器与构建：lockfile 类型、构建/打包脚本。

采集方法见 [references/agents-md-guide.md](references/agents-md-guide.md) 第二节。

### Step 2: Extract（提取约定）

反推项目"应该怎么改代码"的隐含规则：

- 目录结构：入口、业务目录、公共目录（组件 / 工具 / 接口 / 状态 / 类型 / 静态资源）各自放什么。
- 命名与分层：文件/组件/变量命名风格，页面与逻辑、接口、类型的拆分习惯。
- 路由与注册方式：集中式路由表还是约定式文件路由；新页面/新模块的接入点。
- 请求与状态：统一请求封装位置、错误处理、状态管理方案。
- 编码规范：lint / format / tsconfig / 编辑器配置、提交规范（commitlint 等）。
- 构建与运行：安装、本地启动、构建、测试命令，环境变量与配置文件。

### Step 3: Draft（起草）

按 [assets/agents-md-template.md](assets/agents-md-template.md) 的章节起草；每章写到"新 AI/新人照做就能改对代码"的粒度即可，长内容指向具体路径而非展开。**前端项目按 `references/agents-md-guide.md` 第四节做增强。**

### Step 4: Confirm + Write（确认后落盘）

把章节大纲 + 关键结论（技术栈、目录约定、构建命令）先给用户过一眼，确认后写入：

- 无 AGENTS.md → 在目标位置新建。
- 已有 AGENTS.md → 增量合并，保留原有内容。
- 项目已有 `CLAUDE.md` / `.cursor/rules` 等同类文件 → 在 AGENTS.md 中**引用**而非重复搬运，避免多处失同步。

### Step 5: Verify（自检）

- 每条结论都能在仓库里找到出处；不确定项已标注"待补充"。
- 命令（安装/启动/构建/测试）真实存在、可执行。
- 未覆盖或改动原有内容（合并场景）。
- 落到 `references/` 的引用路径真实存在、无深层死链。

## Output Format

```markdown
## AGENTS.md 生成方案（待确认）
- 目标仓库：<路径>　输出位置：<路径>（新建 / 合并到已有）
- 识别结果：语言/框架 <...>　包管理器 <...>　构建 <...>　工程形态 <...>

## 章节大纲
| 章节 | 是否输出 | 主要出处 |
|------|----------|----------|
| 项目概览 | ✓ | README / 入口文件 |
| 技术栈 | ✓ | package.json … |
| 目录结构约定 | ✓ | src/ 实际结构 |
| 编码规范 | ✓ | .eslintrc / tsconfig … |
| 组件库 & UI 规范 | ✓（前端） | 依赖 / 主题配置 |
| 功能模块地图 | ✓ | 路由表 / 目录 |
| 构建与运行 | ✓ | scripts / Makefile |
| 测试 | ✓/待补充 | 测试配置 |

## 落地结果（确认后）
- 新增/修改：<文件>
- 合并保留：<原有内容>
- 待补充：<信息不足项>
```

## Common Mistakes

- 套用通用模板，写"本项目使用 Vue"却不给出依赖出处 → 每条结论标注真实来源。
- 直接覆盖已有 AGENTS.md → 增量合并，保留原文。
- 把功能模块描述写成产品臆测 → 只写代码能支撑的事实。
- 命令凭印象编造（如 `npm run dev` 实为 `pnpm start`）→ 从 scripts 实证。
- 前端项目漏掉组件库/状态/路由/请求约定 → 按前端增强清单补齐。

## Resources

- `references/agents-md-guide.md`：信息采集清单、章节粒度、前端项目增强清单。
- `assets/agents-md-template.md`：AGENTS.md 输出模板。
- 子能力：写 README 转 `readme-bilingual`；出需求方案转 `change-plan`；需要一条龙编排用 `project-kickoff`。
