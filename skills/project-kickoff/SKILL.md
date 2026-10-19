---
name: project-kickoff
description: >
  一条龙编排「吃透项目 → 落地需求」：先通读仓库产出 AGENTS.md（project-onboarding）与中英
  双语 README（readme-bilingual），让 AI 与新人快速建立项目上下文，再针对具体新需求产出
  可评审实施方案（change-plan，含步骤/文件/影响/测试）。当用户说"带我把这个项目跑通并规划
  这个需求""先熟悉代码库再评估这次改动""项目上手指南 + 需求方案一起给我""从了解项目到出方案
  走一遍"时使用。也可用命令 `/project-kickoff <需求描述?> [目标目录]` 直接调用。
  只做其中一步时请直接用对应子 skill，避免重复编排。仅产出文档与方案，不改业务代码。
argument-hint: "<需求描述?> [目标目录]"
---

# Project Kickoff（项目上手 → 需求方案 编排）

把三个独立能力串成一条顺滑的流水线：**先建立项目上下文（AGENTS.md + 双语 README），再基于上下文产出需求方案**。价值在于"先读懂、再动手"——避免在不了解项目约定的情况下凭空做方案。

本 skill 是**编排者**，不重复实现子能力：每一步都转交对应子 skill 执行，本 skill 负责选路、串联、把控确认门槛与汇总交付。

## 设计模式

- **Pipeline（主）**：Onboarding → README → Plan，按阶段推进，阶段间设确认门槛。
- **Inversion（次）**：缺需求描述或目标仓库不明时先问；也可先只做上手步骤。
- **编排（Orchestrator 主）**：调用 `project-onboarding` / `readme-bilingual` / `change-plan` 三个子 skill，自身不产出第三份实现。

## 命令用法

支持斜杠命令直接调用（Cursor Agent 输入 `/` 搜索 `project-kickoff`）：

```
/project-kickoff <需求描述?> [目标目录]
```

- `<需求描述>`：可选，要规划的新需求；给了则跑到 Step 3 出方案，不给则只做上手（Step 1–2）。
- `[目标目录]`：可选，目标仓库；不给则默认当前工作区根目录。
- 示例：
  - `/project-kickoff`（只上手：生成 AGENTS.md + 双语 README）
  - `/project-kickoff 订单列表支持导出 Excel`（上手 + 出该需求方案）
  - `/project-kickoff 新增退款审核页 packages/admin`

无参数直接输入 `/project-kickoff` 时，先确认要做哪几步（默认：仅上手文档）。

## When to Use

- 刚接手/新加入一个仓库，既要快速上手又要评估某个需求的改动
- 用户说"先熟悉项目再给改造方案""上手指南和需求方案一起给我""从了解项目到出方案走一遍"
- 希望一口气拿到 AGENTS.md + README + 需求方案，且各步保持一致的判断

When NOT to use：

- 只做其中一步 → 直接用 `project-onboarding` / `readme-bilingual` / `change-plan`，不必走编排
- 需求与现有模块相似、目标就是照搬生成 → 用 `feature-by-reference`
- 纯 bug 调试 → 用调试类技能

## Gotchas

- **别越俎代庖**：每一步转交对应子 skill，遵循其流程、模板与自检，不另起一套写法。
- **先选路再执行**：Step 0 明确这次要做哪几步，缺需求描述时默认只做上手步骤，不要擅自替用户补需求。
- **阶段确认门槛**：每个阶段产出后**停下来让用户确认**再进入下一阶段；不要在未确认时一路跑到底。
- **方案建立在真实上下文上**：Step 3 出方案要复用 Step 1/2 得到的项目约定（目录、路由、请求封装、命名），而不是重新猜。
- **只产出文档与方案**：全流程不改业务代码；用户在方案确认后要落地时，另行确认再进入编码。
- **已有产物先查**：仓库已有 AGENTS.md / README 时，走合并补充而非覆盖（交由子 skill 处理）。

## Workflow

复制此清单并跟踪进度：

```text
编排进度：
- [ ] Step 0：Route（确认做哪几步 + 目标仓库）
- [ ] Step 1：Onboarding（转交 project-onboarding 产出 AGENTS.md）
- [ ] Step 2：README（转交 readme-bilingual 产出中英双语 README）
- [ ] Step 3：Plan（转交 change-plan 产出需求方案）
- [ ] Step 4：Summarize（汇总交付并给出下一步建议）
```

### Step 0: Route（选路 · 门槛）

确认：目标仓库、这次要做哪几步。

| 用户意图 | 执行步骤 |
|----------|----------|
| 只上手项目 | Step 1 → Step 2 |
| 上手 + 规划某需求 | Step 1 → Step 2 → Step 3 |
| 已有文档，只出需求方案 | 直接 Step 3 |

缺需求描述时默认只做 Step 1–2；目标仓库不明则先问。确认后再执行。

### Step 1: Onboarding（产出 AGENTS.md）

转交 `project-onboarding`，按目标目录生成/合并 AGENTS.md（技术栈、目录与命名约定、编码规范、组件库、模块地图、构建与测试）。产出后**停下确认**再继续。

### Step 2: README（产出中英双语 README）

转交 `readme-bilingual`，产出英文 `README.md` 与中文 `README.zh-CN.md`（已存在则合并补充）。产出后**停下确认**再继续。

### Step 3: Plan（产出需求方案）

转交 `change-plan`，针对需求产出方案（执行步骤、改动文件、输出内容、影响范围、测试建议、待确认项）。**复用 Step 1/2 得到的项目约定**，使文件清单与登记点符合项目实际。

### Step 4: Summarize（汇总交付）

汇总本次各阶段产物与关键结论，给出下一步建议（如按方案实现、转 `feature-by-reference` 生成模块、转 `refactor-extract` 抽离复用）。全流程只出文档与方案，**不改业务代码**。

## Output Format

```markdown
## Project Kickoff 交付摘要
- 目标仓库：<路径>　本次范围：<上手 + 方案 / 仅上手 / 仅方案>

## 阶段产物
| 阶段 | 产出 | 位置 | 状态 |
|------|------|------|------|
| Onboarding | AGENTS.md | <路径> | 新建 / 合并 |
| README | README.md + README.zh-CN.md | <路径> | 新建 / 合并 |
| Plan | 需求方案 | <会话内输出> | 待确认 |

## 关键结论
- 技术栈/约定：<来自 AGENTS.md 的要点>
- 需求方案要点：<一句话 + 影响范围>

## 下一步建议
- <按方案实现 / 转 feature-by-reference / 转 refactor-extract / 补充待确认项>
```

## Common Mistakes

- 用户只想做一步却强行跑全流程 → Step 0 先选路。
- 不等确认就一路跑到方案 → 每阶段设确认门槛。
- 出方案时忽略刚生成的项目约定、文件路径凭猜 → Step 3 复用 Step 1 的结论。
- 把子能力重写一遍（自带一套模板）→ 一律转交对应子 skill。
- 顺手改了业务代码 → 全程只出文档与方案。

## Resources

- 子能力（本 skill 编排它们，也可单独使用）：
  - `project-onboarding`：生成/合并 AGENTS.md（项目上下文）。
  - `readme-bilingual`：生成/合并中英双语 README。
  - `change-plan`：针对新需求产出实施方案。
- 后续落地：`feature-by-reference`（照现有模块开发）、`refactor-extract`（组件/工具/逻辑抽离）。
