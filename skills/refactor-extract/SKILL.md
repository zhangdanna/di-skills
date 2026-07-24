---
name: refactor-extract
description: >
  对项目或模块进行组件提取、工具函数封装与通用逻辑（Hooks/组合式函数）抽象：识别重复的
  UI 片段、跨 UI 的纯计算/格式化/校验逻辑、以及可复用的有状态逻辑，按规范提取为组件、
  utils 与自定义 Hooks，并替换原引用。提取前先给出方案供用户确认，确认后再改动代码。
  当用户说"提取组件""封装工具函数""抽离/抽取通用逻辑""重构复用这段代码""把这段逻辑抽出来"
  "组件化拆分"时使用。也可用命令 `/refactor-extract <目标模块/目录> [范围:组件|工具|逻辑]`
  直接调用。可独立使用，也可作为 feature-by-reference 完成新模块后的重构步骤。
  仅做提取/封装/抽象重构，不做新功能开发，不做纯 bug 调试。
argument-hint: "<目标模块/目录> [范围:组件|工具|逻辑]"
---

# Refactor Extract（组件提取 / 工具封装 / 逻辑抽象）

对指定模块或目录，识别可复用单元并按规范提取为**组件 / 工具函数 / 自定义 Hooks**，替换原有重复代码。核心是"拆解问题的思维方式"：把界面与逻辑视为可组装、可替换、可验证的功能单元。**动手前必须先给方案让用户确认。**

## 设计模式

- **Reviewer（主）**：先扫描、诊断可提取点，产出建议清单，不擅自改代码。
- **Inversion（主）**：提取范围与具体项由用户确认后才执行，避免过度抽象。
- **Generator（次）**：确认后按规范稳定产出组件 / utils / hooks 并替换引用。
- **Tool Wrapper（次）**：详细规范放 `references/`，按需加载。

## 命令用法

支持斜杠命令直接调用（Cursor Agent 输入 `/` 搜索 `refactor-extract`）：

```
/refactor-extract <目标模块/目录> [范围:组件|工具|逻辑]
```

- `<目标模块/目录>`：要重构的模块或目录路径（可为单文件、目录，或"A 与 B 两个相似模块的公共部分"）。
- `[范围:组件|工具|逻辑]`：可选，限定提取类型；不写则三类都评估。
- 示例：
  - `/refactor-extract src/views/order`
  - `/refactor-extract src/views/auto-extract 与 src/views/manual-tips 的公共部分 范围:组件,逻辑`

无参数直接输入 `/refactor-extract` 时，回到 Step 1 询问目标与范围。

## When to Use

- 一段 UI / 逻辑在多处重复，或两个相似模块存在公共部分，想复用
- 用户说"提取组件""封装工具类""抽离通用逻辑""组件化拆分""重构复用"
- `feature-by-reference` 完成新模块后，要抽离新旧模块的公共部分
- 使用命令 `/refactor-extract <目标> [范围]` 显式调用

When NOT to use：

- 开发全新功能（无现成代码可提取）→ 用 `feature-by-reference` 或直接开发
- 纯 bug 调试、报错排查 → 用调试类技能
- 只想审查规范符合度、不改代码 → 用走查类技能

## Gotchas

- **先确认再动手**（硬门槛）：Step 3 给出提取方案（提什么、叫什么、放哪、契约如何），用户确认后才改代码。
- **避免过度抽象**：只提取**确有复用价值**或**确实重复**的部分；一次性、单处使用的代码不要为抽象而抽象。
- **提取后必须替换并验证**：新建组件/工具/Hook 后要替换所有原引用，删除重复代码，确保行为不变。
- **契约清晰**：组件 props（输入）/ events（输出）、工具函数入参出参、Hook 返回值都要明确，禁止组件直接引用外部/全局状态。
- **保持纯净**：工具函数必须是纯函数；副作用（请求、存储、路由、定时器）收敛到 Hooks 或父组件。
- **资源清理不能漏**：Hook 里的定时器、订阅、网络请求，必须在卸载时清理（`onUnmounted` / `useEffect` 清理函数）。

## Workflow

复制此清单并跟踪进度：

```text
重构进度：
- [ ] Step 1：Scope（明确目标模块与提取范围）
- [ ] Step 2：Scan（扫描可提取的组件/工具/逻辑候选）
- [ ] Step 3：Propose（产出提取方案，等用户确认）
- [ ] Step 4：Extract（按规范提取并替换原引用）
- [ ] Step 5：Verify（对照规范 + 行为一致性自检）
```

### Step 1: Scope（明确目标与范围）

优先解析命令参数；不清楚再问最少必要的问题：

- 对哪个模块/目录/文件重构？或哪两个相似模块的公共部分？
- 提取范围：组件 / 工具函数 / 通用逻辑，还是全部评估（默认）。

### Step 2: Scan（扫描候选）

阅读目标代码，按三类识别候选（判定细则见 [references/extraction-standards.md](references/extraction-standards.md)）：

| 类型 | 信号 | 目标产物 |
|------|------|----------|
| 组件 | 重复的 UI 片段、结构相似仅数据不同的区块 | PascalCase 单文件组件 |
| 工具函数 | 跨 UI 的纯计算、格式化、校验、转换 | `src/utils/` 下单一功能文件 |
| 通用逻辑 | 可复用的有状态逻辑、带副作用的流程 | `use` 开头的 Hook / 组合式函数 |

### Step 3: Propose（提取方案 · 硬门槛）

产出建议清单，**先给用户确认**：

- 每项：类型、建议名称、目标位置、契约（props/events、入参出参、返回值）、替换哪些调用点、收益（复用/可维护性）。
- 标注取舍：哪些"建议提取"、哪些"不建议（复用价值低）"。
- 用户确认/挑选后再执行。

### Step 4: Extract（按规范提取）

按 [references/extraction-standards.md](references/extraction-standards.md) 执行，并**替换全部原引用、删除重复代码**：

- 组件：单一职责；`<template>/<script>/<style>` 固定顺序；样式 `scoped`/CSS Modules；props camelCase、事件全小写；单文件 ≤400 行。
- 工具：纯函数；一文件一功能，放 `src/utils/`；禁用万能 `utils.ts`；函数/变量 camelCase、常量 UPPER_CASE。
- 逻辑：Hook 以 `use` 开头，返回响应式状态与方法；副作用收敛；卸载时清理定时器/请求/监听。

### Step 5: Verify（自检）

- 行为一致：提取前后功能不变，原调用点均已替换、无重复残留。
- 规范符合：逐条对照三大规范（组件/工具/逻辑）。
- 契约干净：无对外部/全局状态的隐式依赖；工具函数无副作用；Hook 资源已清理。

## Output Format

```markdown
## 提取方案（待确认）
| 类型 | 建议名称 | 位置 | 契约 | 替换调用点 | 建议 |
|------|----------|------|------|-----------|------|
| 组件 | UserInfoPanel | components/UserInfoPanel.vue | props: user; events: edit | ListPage, DetailPage | 建议提取 |
| 工具 | formatDate | src/utils/formatDate.ts | (d: Date\|string) => string | 3 处 | 建议提取 |
| 逻辑 | useListLoading | hooks/useListLoading.ts | { loading, list, load } | 2 处 | 建议提取 |

## 不建议提取
- <片段>：仅单处使用，复用价值低

## 执行结果（确认后）
- 新增：<文件列表>
- 替换：<调用点列表>
- 自检：行为一致 ✓　规范符合 ✓　资源清理 ✓
```

## Common Mistakes

- 不确认就直接改代码 → Step 3 必须先出方案让用户确认。
- 为抽象而抽象、过度拆分 → 只提取确有复用价值/重复的部分。
- 提取后没替换原引用、留下重复代码 → Step 4 必须替换并删除重复。
- 工具函数夹带副作用、或塞进万能 `utils.ts` → 纯函数 + 一文件一功能。
- 组件直接读写全局/外部状态 → 用 props/events 契约通信。
- Hook 忘记清理定时器/请求/监听 → 卸载钩子里必须释放资源。

## Resources

- `references/extraction-standards.md`：组件提取 / 工具函数 / 通用逻辑封装的完整规范与判定标准。
