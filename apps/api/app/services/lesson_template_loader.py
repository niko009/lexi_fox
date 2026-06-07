from __future__ import annotations

import json
from pathlib import Path


LESSON_TEMPLATES_ROOT = Path(__file__).resolve().parent.parent / "templates" / "lessons"
SUPPORTED_LEVELS = {"beginner", "elementary", "intermediate"}


class LessonTemplateLoaderError(ValueError):
    pass


def _level_dir(level: str) -> Path:
    if level not in SUPPORTED_LEVELS:
        raise LessonTemplateLoaderError(f"unsupported level: {level}")
    return LESSON_TEMPLATES_ROOT / level


def list_templates(level: str) -> list[dict]:
    level_path = _level_dir(level)
    templates: list[dict] = []

    for file_path in sorted(level_path.glob("*.json")):
        with file_path.open("r", encoding="utf-8") as file:
            templates.append(json.load(file))

    if not templates:
        raise LessonTemplateLoaderError(f"no templates found for level: {level}")

    return templates


def get_template(level: str, template_id: str) -> dict:
    for template in list_templates(level):
        if template.get("template_id") == template_id:
            return template

    raise LessonTemplateLoaderError(
        f"template not found for level={level}: {template_id}"
    )


def choose_template(level: str, topic: str | None = None) -> dict:
    templates = list_templates(level)

    if topic is None:
        return templates[0]

    for template in templates:
        if template.get("topic") == topic:
            return template

    return templates[0]
