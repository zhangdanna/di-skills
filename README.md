# di-skills

一套自维护的 **Agent Skills** 库，遵循 [Agent Skills 开放标准](https://agentskills.io)（Anthropic Agent Skills 格式）。

本项目**完全自包含**：规范、模板、校验脚本均在仓库内维护，不依赖任何外部仓库。

## 项目结构

```
di-skills/
├── ai-ui-review/                 # skill：UI 规范走查（AI Review）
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
2. 参照 `templates/SKILL.md` 新建 `<skill-name>/SKILL.md`（目录名 = frontmatter `name`，小写连字符）。
3. 细节放 `references/`、脚本放 `scripts/`、输出资源放 `assets/`。
4. 运行 `python scripts/validate-skills.py --skill <skill-name>` 校验。

## 参考

- [Agent Skills 规范](https://agentskills.io)
- 编写规范详见 [`docs/skill-authoring-guide.md`](docs/skill-authoring-guide.md)
