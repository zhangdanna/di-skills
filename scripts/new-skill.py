#!/usr/bin/env python3
"""从模板生成新 skill 目录。

用法:
    python scripts/new-skill.py my-skill
    python scripts/new-skill.py my-skill --title "My Skill"
    python scripts/new-skill.py my-skill --argument-hint "<目标> [选项]"
    python scripts/new-skill.py my-skill --manual-only
    python scripts/new-skill.py my-skill --force

生成后请编辑 skills/<name>/SKILL.md 中的占位内容，再运行 validate-skills.py 校验。
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_NAME_LEN = 64

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = REPO_ROOT / "templates" / "SKILL.md"
DEFAULT_SKILLS_DIR = REPO_ROOT / "skills"

MANUAL_ONLY_COMMENT = (
    "# disable-model-invocation: true  # 可选：仅允许 /{skill_name} 显式调用；"
    "低频/高危 skill 建议开启"
)


def title_from_name(name: str) -> str:
    return " ".join(part.capitalize() for part in name.split("-"))


def validate_skill_name(name: str) -> str:
    name = name.strip()
    if not name:
        raise ValueError("skill 名称不能为空")
    if len(name) > MAX_NAME_LEN:
        raise ValueError(f"skill 名称超过 {MAX_NAME_LEN} 字符：{name}")
    if not NAME_PATTERN.match(name):
        raise ValueError(
            f"skill 名称格式非法：{name!r}（应为小写字母、数字、连字符，如 my-skill）"
        )
    return name


def validate_title_not_skill_name(skill_name: str, title: str | None) -> None:
    """--title 若形如 kebab-case 标识符，用户常误以为它是 skill 名称。"""
    if title is None:
        return
    normalized = title.strip()
    if NAME_PATTERN.match(normalized) and normalized != skill_name:
        raise ValueError(
            f'--title "{normalized}" 看起来像 skill 名称，但只会写入正文 # 标题，'
            f"不会变成 name / 目录名 / 斜杠命令（当前为 {skill_name!r}）。\n"
            f'若 skill 名称应为 "{normalized}"，请运行：\n'
            f"  python scripts/new-skill.py {normalized}"
        )


def render_template(
    template: str,
    *,
    skill_name: str,
    title: str,
    argument_hint: str,
    manual_only: bool,
) -> str:
    content = (
        template.replace("{{skill_name}}", skill_name)
        .replace("{{Skill 标题}}", title)
        .replace("{{argument_hint}}", argument_hint)
    )

    manual_comment = MANUAL_ONLY_COMMENT.format(skill_name=skill_name)
    if manual_only:
        content = content.replace(manual_comment, "disable-model-invocation: true")

    return content


def create_skill(
    skill_name: str,
    *,
    skills_dir: Path,
    title: str | None,
    argument_hint: str,
    manual_only: bool,
    force: bool,
) -> Path:
    skill_name = validate_skill_name(skill_name)
    skill_dir = skills_dir / skill_name
    skill_md = skill_dir / "SKILL.md"

    if skill_dir.exists() and not force:
        raise FileExistsError(
            f"目录已存在：{skill_dir}\n"
            "使用 --force 覆盖，或换一个 skill 名称。"
        )

    if not TEMPLATE_PATH.is_file():
        raise FileNotFoundError(f"模板不存在：{TEMPLATE_PATH}")

    resolved_title = title or title_from_name(skill_name)
    validate_title_not_skill_name(skill_name, title)
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    content = render_template(
        template,
        skill_name=skill_name,
        title=resolved_title,
        argument_hint=argument_hint,
        manual_only=manual_only,
    )

    skill_dir.mkdir(parents=True, exist_ok=True)
    skill_md.write_text(content, encoding="utf-8")
    return skill_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="从模板生成新 skill")
    parser.add_argument("name", help="skill 名称（小写连字符，如 my-skill）")
    parser.add_argument(
        "--skills-dir",
        type=Path,
        default=DEFAULT_SKILLS_DIR,
        help="skill 输出根目录（默认：di-skills/skills）",
    )
    parser.add_argument(
        "--title",
        type=str,
        default=None,
        help="SKILL.md 正文 # 标题（仅展示用，不影响 name / 目录 / 斜杠命令）",
    )
    parser.add_argument(
        "--argument-hint",
        type=str,
        default="<参数>",
        help='斜杠命令参数提示（默认："<参数>"）',
    )
    parser.add_argument(
        "--manual-only",
        action="store_true",
        help="开启 disable-model-invocation，仅允许 /skill-name 显式调用",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="目标目录已存在时覆盖 SKILL.md",
    )
    args = parser.parse_args()

    try:
        skill_dir = create_skill(
            args.name,
            skills_dir=args.skills_dir.resolve(),
            title=args.title,
            argument_hint=args.argument_hint,
            manual_only=args.manual_only,
            force=args.force,
        )
    except (ValueError, FileExistsError, FileNotFoundError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1

    skill_name = validate_skill_name(args.name)
    print(f"已生成：{skill_dir / 'SKILL.md'}")
    print()
    print("下一步：")
    print(f"  1. 编辑 {skill_dir / 'SKILL.md'}，替换 {{...}} 占位内容")
    print(f"  2. python scripts/validate-skills.py --skill {skill_name}")
    print("  3. 完全重启 Cursor 后，在 Agent 中输入 / 搜索该 skill")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
