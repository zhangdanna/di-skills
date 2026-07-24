---
name: {{skill_name}}
description: >
  {{一句话说清「做什么 + 何时触发 + 用户会说的关键词」，第三人称，避免空泛。可写明不适用场景以避免误触发。}}
  也可用命令 `/{{skill_name}} {{argument_hint}}` 直接调用。
argument-hint: "{{argument_hint}}"
# disable-model-invocation: true  # 可选：仅允许 /{{skill_name}} 显式调用；低频/高危 skill 建议开启
---

# {{Skill 标题}}

## Overview

{{一句话说清这个 skill 能做什么。}}

## 设计模式

{{声明主模式（Tool Wrapper / Generator / Reviewer / Inversion / Pipeline），必要时标注次模式。}}

## 命令用法

支持斜杠命令直接调用（Cursor Agent 输入 `/` 搜索 `{{skill_name}}`）：

```
/{{skill_name}} {{argument_hint}}
```

- `{{argument_hint}}`：{{必填参数含义}}
- {{可选参数}}：{{含义}}
- 示例：
  - `/{{skill_name}} {{示例 1}}`
  - `/{{skill_name}} {{示例 2}}`

无参数直接输入 `/{{skill_name}}` 时，{{回到哪一步 / 询问什么}}。

## When to Use

- [触发场景 / 用户会说的话]
- 使用命令 `/{{skill_name}} {{argument_hint}}` 显式调用

When NOT to use：

- [不适用的场景，避免与相邻 skill 抢触发]

## Gotchas

- [模型最容易犯的错] → [应该怎么做]

## Workflow

复制此清单并跟踪进度：

```text
- [ ] Step 1：...
- [ ] Step 2：...
- [ ] Step 3：验证 / 输出
```

1. [第一步]
2. [第二步]
3. [验证步骤]

## Output Format

```markdown
[期望的输出结构]
```

## Common Mistakes

- [常见错误] → [修正方式]

## Resources

- 详细规则 / 长文档放 `references/`
- 可执行、可复用的重复操作放 `scripts/`
- 输出用的模板 / 图标 / 字体放 `assets/`
