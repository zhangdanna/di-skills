# di-skills 技能编写规范

本规范是 di-skills 项目自带的 skill 编写标准，独立维护。
配套校验脚本：`scripts/validate-skills.py`；新技能模板：`templates/SKILL.md`。

## 这套规范的来源与地位

| 内容 | 来源 | 地位 |
|------|------|------|
| `SKILL.md` + YAML frontmatter + `references`/`scripts`/`assets` 目录结构 | Anthropic **Agent Skills** 官方格式，[agentskills.io](https://agentskills.io) 开放标准 | **事实标准**（Claude Code / Codex / Cursor / Kimi 均采用） |
| 渐进式披露、description 只写触发条件、≤500 行、name=目录名 | Anthropic 官方编写指南 | **主流强建议 / 硬约束** |
| 五种设计模式（Tool Wrapper / Generator / Reviewer / Inversion / Pipeline） | Google Cloud Agent 设计模式 | **最佳实践框架**（非强制） |

结论：**格式与校验规则按标准执行；设计模式作为写好 skill 的思维工具。**

---

## 一、什么是 skill

一个 skill 是一个**文件夹能力单元**，不是单个 Markdown 文件：

```
skill-name/
├── SKILL.md          # 必需：YAML frontmatter + Markdown 正文
├── references/       # 可选：细节文档，按需被 Read 进上下文
├── scripts/          # 可选：确定性/重复动作的可执行脚本
└── assets/           # 可选：输出用的模板、图标、字体等资源
```

- 目录名 = frontmatter 的 `name`，均为 **小写连字符**（kebab-case）。
- 每个 skill 独立自包含，`references`/`scripts`/`assets` 的引用都相对于自身目录。

---

## 二、渐进式披露（Progressive Disclosure）

这是整套规范的灵魂——三级加载，按需付费上下文：

1. **Metadata（name + description）**：始终在上下文中（约 100 词），决定 skill 是否被触发。
2. **SKILL.md 正文**：skill 触发后才加载，**理想 < 500 行**，只放高层流程。
3. **捆绑资源（references/scripts/assets）**：真正需要时才读；脚本甚至不用读入即可执行。

**要点：**
- SKILL.md 只保留核心流程；详细规则、长清单、示例拆到 `references/`。
- 大参考文件（> 300 行）加目录（TOC）。
- 支持多领域/框架时，按变体拆分 references，让模型只读相关的一份。
- 所有 `references/` 从 SKILL.md **一级链接**，不要多层深跳。

---

## 三、frontmatter 规范

```yaml
---
name: skill-name          # 必需，小写连字符，= 目录名，≤64 字符
description: ...           # 必需，≤1024 字符，只写「做什么 + 何时用 + 关键词」
argument-hint: "..."       # 可选，斜杠命令参数提示（Cursor `/` 菜单展示）
disable-model-invocation: true  # 可选，仅允许 /skill-name 显式调用
---
```

**校验器只允许以下字段**（其余会报错）：
`name`、`description`、`license`、`compatibility`、`metadata`、`allowed-tools`、`disable-model-invocation`、`argument-hint`。

### 斜杠命令（Cursor `/skill-name`）

新建 skill 时，模板 `templates/SKILL.md` 已预留命令相关占位，替换 `{{skill_name}}` 后应包含：

1. **description** 末尾写明：`也可用命令 /skill-name <参数> 直接调用。`
2. **argument-hint**：参数占位提示，如 `"<页面路径> [仅查:类别]"`
3. **正文「命令用法」**：命令格式、参数说明、示例（参照 `ai-ui-review`、`fund-advisor`）
4. **disable-model-invocation**（按需）：低频/高危 skill 设为 `true`，禁止自动触发，只允许斜杠显式调用

> Cursor 在**启动时**扫描 `~/.cursor/skills/`，新增 skill 后需完全重启 Cursor；`/skill-name` 仅在 **Agent** 模式可用。

### description 是触发规则，不是简介

- 同时写清「**做什么** + **什么时候用** + 用户真实会说的关键词」。
- 用第三人称，避免"帮助处理各种内容"这类空泛描述。
- 可写明**不适用场景**，避免与相邻 skill 抢触发。
- 适当"pushy"：模型倾向于**欠触发**，描述宁可主动些。
- **不要把完整工作流写进 description**，否则模型会照 description 直接干、跳过正文。
- 低频高危 skill 加 `disable-model-invocation: true`，只允许显式调用。

---

## 四、正文标准骨架

用 `python scripts/new-skill.py <name>` 从 `templates/SKILL.md` 生成骨架（自动填入 `name`、斜杠命令、`argument-hint`）；或手动复制模板。骨架包含：

- **Overview**：一句话能力说明
- **设计模式**：声明主/次模式
- **When to Use / When NOT to use**：正反触发边界
- **Gotchas**：模型最容易犯的错 → 对应做法
- **Workflow**：有序步骤，含**必须确认的硬门槛**（该停就停）
- **Output Format**：固定输出结构，方便下游稳定消费
- **Common Mistakes**：常见错误 → 修正
- **Resources**：指向 references/scripts/assets

---

## 五、五种设计模式

写 skill 前先判断它属于哪种模式，据此选对结构：

| 模式 | 核心价值 | 常配合 | 典型场景 |
|------|----------|--------|----------|
| **Tool Wrapper** | 提供按需知识 | `references/` | 文档知识库、SDK/API/CLI 用法 |
| **Generator** | 稳定产出结构化结果 | `assets/` 模板 + 风格 `references/` | 文档/报告生成、模板化写作 |
| **Reviewer** | 评审、诊断、发现问题 | checklist / rubric | 代码审查、规范走查、质量检查 |
| **Inversion** | 先提问收集信息，不急着产出 | 硬门槛 | 需求澄清、方案规划、复杂配置 |
| **Pipeline** | 按阶段顺序执行 | 检查点 + 阶段门槛 | 多步骤工作流、高风险流程 |

模式可组合，但要分清主次，并在「设计模式」章节写清楚。

---

## 六、写作风格

- **解释 why，而非堆砌 MUST**：满屏大写 ALWAYS/NEVER 是黄旗；讲清"为什么重要"比强硬命令更有效。
- **避免 railroading**：指令别写太死，否则复用性差。
- **避免 overfitting**：别只对某几个例子有效，要能泛化到同类任务。
- **该脚本化就脚本化**：高重复、确定性的动作封装进 `scripts/`，别让模型每次手工重来。
- **assets 只放输出资源**，不放说明文档；不要塞无用的 README/CHANGELOG 噪音。

---

## 七、校验规则（scripts/validate-skills.py 会检查）

- frontmatter 只包含允许字段。
- `name` 为小写连字符、= 目录名、≤64 字符。
- `description` 非空、≤1024 字符。
- SKILL.md 正文非空、总行数 ≤500。
- SKILL.md 中引用的 `references/`、`scripts/`、`assets/` 资源文件**必须真实存在**。

运行：

```bash
pip install -r requirements.txt
python scripts/validate-skills.py                 # 校验全部
python scripts/validate-skills.py --skill <name>  # 校验单个
```

---

## 八、提交前自查清单

- [ ] 目录名 = `name`，小写连字符
- [ ] `description` 能独立表达触发条件，含真实关键词，不含完整工作流
- [ ] 需要斜杠命令时：`description` 含 `/skill-name`、`argument-hint` 与正文「命令用法」已填写
- [ ] 低频/高危 skill 已设 `disable-model-invocation: true`（仅显式 `/skill-name` 调用）
- [ ] frontmatter 无多余字段
- [ ] SKILL.md ≤ 500 行，细节已拆到 `references/`
- [ ] references 一级链接、无大段与 SKILL.md 重复
- [ ] 有 When NOT to use / Gotchas / 固定 Output Format
- [ ] 重复确定动作已脚本化，assets 只放输出资源
- [ ] `python scripts/validate-skills.py` 通过
