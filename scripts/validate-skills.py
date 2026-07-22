#!/usr/bin/env python3
"""校验 di-skills 仓库中的所有 skill 是否符合 Agent Skills 规范。

本脚本为 di-skills 自带，独立运行，不依赖任何外部仓库。

用法:
    python scripts/validate-skills.py                # 校验全部 skill
    python scripts/validate-skills.py --skill ai-ui-review
    python scripts/validate-skills.py --skills-dir <目录>

规则参见 docs/skill-authoring-guide.md。
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print(
        "缺少依赖 pyyaml。请先安装：pip install -r requirements.txt",
        file=sys.stderr,
    )
    sys.exit(1)

# frontmatter 允许出现的字段（Agent Skills 标准 + 常用扩展）
ALLOWED_FRONTMATTER_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
    "disable-model-invocation",
    "argument-hint",
}

# name 必须是小写连字符（kebab-case）
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

# 扫描 skill 时跳过的目录（基础设施 / 非 skill 目录）
SKIP_DIRS = {"scripts", "templates", "docs", ".git", "node_modules", "__pycache__"}

# SKILL.md 正文中引用捆绑资源的相对链接
RESOURCE_LINK_PATTERN = re.compile(r"\((?:\./)?((?:references|scripts|assets)/[^)\s]+)\)")

MAX_DESCRIPTION_LEN = 1024
MAX_NAME_LEN = 64
MAX_SKILL_MD_LINES = 500


def parse_frontmatter(content: str) -> tuple[dict | None, str | None]:
    """解析 SKILL.md 顶部的 YAML frontmatter。返回 (数据, 错误信息)。"""
    if not content.startswith("---"):
        return None, "缺少 YAML frontmatter（文件必须以 --- 开头）"
    match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return None, "frontmatter 块格式非法（缺少闭合的 ---）"
    try:
        data = yaml.safe_load(match.group(1))
    except yaml.YAMLError as exc:
        return None, f"YAML 解析失败：{exc}"
    if not isinstance(data, dict):
        return None, "frontmatter 必须是键值映射"
    return data, None


def validate_skill(skill_dir: Path) -> list[str]:
    """校验单个 skill 目录，返回错误列表（空列表表示通过）。"""
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return [f"{skill_dir.name}: 未找到 SKILL.md"]

    content = skill_md.read_text(encoding="utf-8")
    frontmatter, err = parse_frontmatter(content)
    if err:
        return [f"{skill_dir.name}: {err}"]

    # 1) frontmatter 字段白名单
    unexpected = set(frontmatter.keys()) - ALLOWED_FRONTMATTER_KEYS
    if unexpected:
        errors.append(
            f"{skill_dir.name}: 出现未知 frontmatter 字段：{', '.join(sorted(unexpected))}"
        )

    # 2) name 校验
    name = frontmatter.get("name")
    if not name:
        errors.append(f"{skill_dir.name}: frontmatter 缺少 name")
    elif not isinstance(name, str):
        errors.append(f"{skill_dir.name}: name 必须是字符串")
    else:
        name = name.strip()
        if name != skill_dir.name:
            errors.append(
                f"{skill_dir.name}: frontmatter name '{name}' 必须与目录名一致"
            )
        if not NAME_PATTERN.match(name):
            errors.append(f"{skill_dir.name}: name 格式非法 '{name}'（应为小写连字符）")
        if len(name) > MAX_NAME_LEN:
            errors.append(f"{skill_dir.name}: name 超过 {MAX_NAME_LEN} 字符")

    # 3) description 校验
    description = frontmatter.get("description")
    if not description:
        errors.append(f"{skill_dir.name}: frontmatter 缺少 description")
    elif not isinstance(description, str) or not description.strip():
        errors.append(f"{skill_dir.name}: description 必须是非空字符串")
    elif len(description.strip()) > MAX_DESCRIPTION_LEN:
        errors.append(
            f"{skill_dir.name}: description 超过 {MAX_DESCRIPTION_LEN} 字符"
        )

    # 4) 正文非空
    body = content.split("---", 2)[-1].strip()
    if not body:
        errors.append(f"{skill_dir.name}: SKILL.md 正文为空")

    # 5) 行数限制（渐进式披露）
    line_count = len(content.splitlines())
    if line_count > MAX_SKILL_MD_LINES:
        errors.append(
            f"{skill_dir.name}: SKILL.md 共 {line_count} 行，超过 {MAX_SKILL_MD_LINES} 行"
            "（请用 references/ 做渐进式披露）"
        )

    # 6) 捆绑资源链接指向的文件必须存在
    for rel_path in RESOURCE_LINK_PATTERN.findall(body):
        target = (skill_dir / rel_path).resolve()
        if not target.exists():
            errors.append(
                f"{skill_dir.name}: SKILL.md 引用的资源不存在：{rel_path}"
            )

    return errors


def discover_skills(skills_root: Path) -> list[Path]:
    """在 skills_root 下发现所有 skill 目录（含 SKILL.md，跳过基础设施目录）。"""
    if not skills_root.is_dir():
        return []
    skills: list[Path] = []
    for child in sorted(skills_root.iterdir()):
        if not child.is_dir() or child.name in SKIP_DIRS or child.name.startswith("."):
            continue
        if (child / "SKILL.md").exists():
            skills.append(child)
    return skills


def main() -> int:
    parser = argparse.ArgumentParser(description="校验 di-skills 中的 skill")
    parser.add_argument(
        "--skills-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "skills",
        help="skill 所在根目录（默认：di-skills/skills）",
    )
    parser.add_argument(
        "--skill",
        type=str,
        default=None,
        help="只校验指定名称的单个 skill",
    )
    args = parser.parse_args()

    skills_root = args.skills_dir.resolve()
    skills = discover_skills(skills_root)

    if args.skill:
        skills = [p for p in skills if p.name == args.skill]
        if not skills:
            print(f"未找到 skill：{args.skill}", file=sys.stderr)
            return 1

    if not skills:
        print(f"{skills_root} 下未发现任何 skill")
        return 0

    all_errors: list[str] = []
    for skill in skills:
        all_errors.extend(validate_skill(skill))

    if all_errors:
        print("校验未通过：\n")
        for err in all_errors:
            print(f"  - {err}")
        return 1

    print(f"OK：{len(skills)} 个 skill 校验通过")
    for skill in skills:
        print(f"  - {skill.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
