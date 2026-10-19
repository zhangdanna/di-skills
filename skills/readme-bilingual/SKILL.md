---
name: readme-bilingual
description: >
  为代码仓库生成或补全中英双语 README（英文 `README.md` 为主、中文 `README.zh-CN.md` 对照，
  两版互相链接），内容简洁、面向新开发者：项目简介、核心特性、技术栈、快速开始（安装/运行/
  构建）、目录结构、常用脚本、配置说明、贡献指引、License。命令一律从真实配置文件与脚本
  实证，不编造。当用户说"补个 README""项目没有 README 帮我写一份""生成中英文 README"
  "README 太简/太乱重写一下""让新同学照着就能跑起来"时使用。已有 README 时以合并、补充为
  原则，不整体覆盖。也可用命令 `/readme-bilingual [目标目录] [语言:en|zh]` 直接调用。
  仅产出 README 文档，不改业务代码；写 AGENTS.md 用 project-onboarding。
argument-hint: "[目标目录] [语言:en|zh]"
---

# Readme Bilingual（中英双语 README）

为仓库产出**一份新开发者三分钟就能跑起来**的 README：英文为主、中文对照，两版结构一致、互相链接。核心是**简洁**与**可执行**——不写设计散文，只写"是什么、怎么跑、怎么改"。

## 设计模式

- **Generator（主）**：以固定结构 + 模板稳定产出中英两版。
- **Tool Wrapper（主）**：结构规范、双语对照写法、易上手要点放 `references/`。
- **Inversion（次）**：目标仓库、语言偏好不明时先确认，不猜。

## 命令用法

支持斜杠命令直接调用（Cursor Agent 输入 `/` 搜索 `readme-bilingual`）：

```
/readme-bilingual [目标目录] [语言:en|zh]
```

- `[目标目录]`：可选，要写 README 的仓库/子目录；不给则默认当前工作区根目录。
- `[语言:en|zh]`：可选，仅生成单语时的主语言；不给则**同时生成中英两版**。
- 示例：
  - `/readme-bilingual`
  - `/readme-bilingual packages/sdk 语言:en`

无参数直接输入 `/readme-bilingual` 时，默认对当前项目根目录生成中英双语 README。

## When to Use

- 仓库没有 README，或 README 过于简陋/过时，需要重写或补全
- 用户说"补个 README""写份中英文说明""让新人照着能跑起来"
- 开源/交付前需要双语文档

When NOT to use：

- 要写面向 AI 改代码的项目上下文（目录/编码/模块约定）→ 用 `project-onboarding`（AGENTS.md）
- 针对具体新需求评估改动 → 用 `change-plan`
- 只想补 API 细节文档而非上手 README → 另建专门文档

## Gotchas

- **命令必须实证**：安装/启动/构建/测试命令一律来自 `package.json` 的 `scripts`、`Makefile`、`pom.xml`、`docker-compose.yml` 等；**禁止凭印象编造**（如实际是 `pnpm start` 却写 `npm run dev`）。
- **已有 README 就合并**：保留其中有价值的内容与徽章，只补缺失章节、修正过时命令；不整体覆盖，差异在交付说明里列出。
- **双语严格对齐**：两版章节顺序、结构一一对应；英文为基准、中文为准确对照（术语保留通用英文，如 CI、CLI）。顶部加语言切换链接（`English | 简体中文`）。
- **简洁优先**：README 只回答"是什么 / 怎么用 / 怎么跑"，细节指向专门文档；避免把架构设计、内部约定塞进来。
- **命名沿用项目习惯**：默认 `README.md`（英）+ `README.zh-CN.md`（中）；项目已有 `README_EN.md` 等先例则沿用它并保持对称。
- **不吹牛**：特性只写代码/配置能支撑的，不写未实现的规划。

## Workflow

复制此清单并跟踪进度：

```text
生成进度：
- [ ] Step 1：Inspect（检查现有 README 与命名/语言习惯）
- [ ] Step 2：Collect（从配置与脚本采集事实）
- [ ] Step 3：Draft（先英文后中文，结构对齐）
- [ ] Step 4：Cross-link + Write（互加语言切换链接并落盘）
- [ ] Step 5：Verify（命令可跑、双语一致、简洁）
```

### Step 1: Inspect（现状检查）

- 是否已有 `README*`？语言、命名、结构如何？有则确定"合并点"，无则新建。
- 项目面向谁（内部团队 / 开源用户 / SDK 使用方）？决定详略与语气。
- 命名与语言偏好：沿用项目既有习惯，否则用默认 `README.md`（英）+ `README.zh-CN.md`（中）。

### Step 2: Collect（采集事实）

从仓库读出可写进 README 的事实（**每条都要有出处**）：

- 项目名/定位：`package.json` 的 `name`/`description`、已有文档、入口代码。
- 技术栈与运行环境：依赖清单、`.nvmrc`、`engines`、Docker 镜像。
- 安装/运行/构建/测试命令：`scripts`、`Makefile`、构建配置。
- 目录结构：顶层与关键目录的职责。
- 配置项：`.env.example`、`config/`、必填环境变量。
- License 与贡献入口：`LICENSE`、`CONTRIBUTING.md`。

采集与结构细节见 [references/readme-bilingual-guide.md](references/readme-bilingual-guide.md)。

### Step 3: Draft（起草）

按 [assets/readme-template.md](assets/readme-template.md) 起草：**先写英文版**（作为基准），再逐节对照写中文版，保证结构与命令完全一致。

### Step 4: Cross-link + Write（互链并落盘）

- 两版顶部加语言切换：`English | [简体中文](./README.zh-CN.md)`（中文版反向指向 `README.md`）。
- 英文写入 `README.md`、中文写入 `README.zh-CN.md`（或项目既有对称命名）。
- 落盘前把章节大纲 + 关键命令给用户过一眼；合并场景先说明保留/修改了哪些内容。

### Step 5: Verify（自检）

- 所有命令真实存在、按顺序能跑通（安装 → 启动 → 构建 → 测试）。
- 双语章节一一对应，语言切换链接可达、文件名一致。
- 无凭空特性、无过时信息；整体足够短，新人能快速读完。
- 未覆盖或损坏原有 README 内容（合并场景）。

## Output Format

```markdown
## README 生成方案（待确认）
- 目标仓库：<路径>　交付语言：中英双语 / 仅 <en|zh>
- 现状：<无 README / 已有 README（合并）>　命名：<README.md + README.zh-CN.md>

## 章节大纲
| 章节 | 主要内容 | 出处 |
|------|----------|------|
| 项目简介 | … | package.json |
| 核心特性 | … | 代码/文档 |
| 快速开始 | 安装/运行/构建 | scripts |
| 目录结构 | … | src/ |
| 配置 | … | .env.example |
| 贡献 & License | … | CONTRIBUTING / LICENSE |

## 落地结果（确认后）
- 新增/修改：<README.md>、<README.zh-CN.md>
- 合并保留：<原有内容>
- 关键命令（实证）：<install / start / build / test>
```

## Common Mistakes

- 命令凭印象写、与 `scripts` 不符 → 从配置逐条核对。
- 中英两版结构错位、命令不一致 → 英文为基准，中文逐节对照。
- 覆盖已有 README，丢失原有徽章/说明 → 合并补充，不整体重写。
- README 写成架构散文、又长又难读 → 只保留上手必需信息，细节外链。
- 写了未实现的"特性" → 只写代码可支撑的内容。

## Resources

- `references/readme-bilingual-guide.md`：结构规范、双语对照写法、易上手要点、事实采集清单。
- `assets/readme-template.md`：中英双语 README 输出模板。
- 子能力：项目上下文（AGENTS.md）转 `project-onboarding`；需求方案转 `change-plan`；一条龙编排用 `project-kickoff`。
