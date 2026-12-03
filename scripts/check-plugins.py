#!/usr/bin/env python3
"""Validate Claude Code plugins listed in .claude-plugin/marketplace.json."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ALLOWED_PLUGIN_KEYS = frozenset(
    {
        "name",
        "description",
        "author",
        "homepage",
        "repository",
        "license",
        "keywords",
        "commands",
        "agents",
        "skills",
        "hooks",
        "mcpServers",
        "outputStyles",
        "lspServers",
    }
)

KEY_RE = re.compile(r"^([A-Za-z0-9_-]+)\s*:(.*)$")
BLOCK_SCALAR_RE = re.compile(r"^[|>](?:[+-]\d*|\d*[+-]?)$")


def read_json_object(path: Path) -> tuple[dict | None, str | None]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        return None, f"ファイルを読み込めない ({exc})"
    except json.JSONDecodeError as exc:
        return None, f"JSON として読めない ({exc})"
    if not isinstance(data, dict):
        return None, "JSON のルートがオブジェクトではない"
    return data, None


def unquote_scalar(raw: str) -> tuple[str, bool]:
    if len(raw) >= 2 and raw[0] == '"' and raw[-1] == '"':
        try:
            decoded = json.loads(raw)
        except json.JSONDecodeError:
            decoded = raw[1:-1]
        return decoded, ("\n" in decoded or "\r" in decoded)
    if len(raw) >= 2 and raw[0] == "'" and raw[-1] == "'":
        return raw[1:-1].replace("''", "'"), False
    if raw.startswith(('"', "'")):
        return raw, True
    return raw, False


def parse_frontmatter(text: str) -> tuple[dict[str, tuple[str, bool]] | None, str | None]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, "frontmatter が無い"

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() in ("---", "..."):
            end_idx = idx
            break
    if end_idx is None:
        return None, "frontmatter が閉じていない"

    fm_lines = lines[1:end_idx]
    fields: dict[str, tuple[str, bool]] = {}
    idx = 0
    while idx < len(fm_lines):
        line = fm_lines[idx]
        idx += 1
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = KEY_RE.match(line)
        if not match:
            continue

        key = match.group(1)
        raw_val = match.group(2).strip()
        cont_lines: list[str] = []
        while idx < len(fm_lines):
            next_line = fm_lines[idx]
            if next_line.strip() == "" or next_line[0] in (" ", "\t"):
                cont_lines.append(next_line)
                idx += 1
            else:
                break
        while cont_lines and cont_lines[-1].strip() == "":
            cont_lines.pop()

        if BLOCK_SCALAR_RE.match(raw_val):
            value = "\n".join(cl.strip() for cl in cont_lines if cl.strip())
            fields[key] = (value, True)
        elif cont_lines:
            parts = ([raw_val] if raw_val else []) + [
                cl.strip() for cl in cont_lines if cl.strip()
            ]
            fields[key] = ("\n".join(parts), True)
        else:
            fields[key] = unquote_scalar(raw_val)

    return fields, None


def check_frontmatter_file(
    path: Path,
    *,
    require_single_line_description: bool,
    expected_name: str | None = None,
) -> list[tuple[Path, str]]:
    errors: list[tuple[Path, str]] = []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [(path, f"ファイルを読み込めない ({exc})")]

    fields, err = parse_frontmatter(text)
    if err is not None:
        return [(path, err)]
    assert fields is not None

    name_entry = fields.get("name")
    if name_entry is None or not name_entry[0].strip():
        errors.append((path, "frontmatter に name が無い"))
    elif name_entry[1]:
        errors.append((path, "frontmatter の name が複数行になっている"))
    elif expected_name is not None and name_entry[0].strip() != expected_name:
        errors.append(
            (
                path,
                f"frontmatter の name '{name_entry[0].strip()}' がフォルダ名 '{expected_name}' と一致しない",
            )
        )

    desc_entry = fields.get("description")
    if desc_entry is None or not desc_entry[0].strip():
        errors.append((path, "frontmatter に description が無い"))
    elif require_single_line_description and desc_entry[1]:
        errors.append((path, "frontmatter の description が1行ではない"))

    return errors


def check_plugin_dir(
    plugin_dir: Path, expected_name: str
) -> list[tuple[Path, str]]:
    errors: list[tuple[Path, str]] = []
    plugin_json_path = plugin_dir / ".claude-plugin" / "plugin.json"
    if not plugin_json_path.is_file():
        errors.append((plugin_json_path, "plugin.json が無い"))
    else:
        plugin_data, err = read_json_object(plugin_json_path)
        if err is not None:
            errors.append((plugin_json_path, err))
        else:
            assert plugin_data is not None
            plugin_name = plugin_data.get("name")
            if plugin_name != expected_name:
                errors.append(
                    (
                        plugin_json_path,
                        f"name '{plugin_name}' が marketplace.json の '{expected_name}' と一致しない",
                    )
                )
            if "version" in plugin_data:
                errors.append((plugin_json_path, "version キーは書かない"))
            unknown_keys = sorted(
                set(plugin_data.keys()) - ALLOWED_PLUGIN_KEYS - {"version"}
            )
            for key in unknown_keys:
                errors.append((plugin_json_path, f"知られていないキー '{key}' がある"))

    for skill_md in sorted(plugin_dir.glob("skills/*/SKILL.md")):
        errors.extend(
            check_frontmatter_file(
                skill_md,
                require_single_line_description=True,
                expected_name=skill_md.parent.name,
            )
        )

    hooks_json_path = plugin_dir / "hooks" / "hooks.json"
    if hooks_json_path.exists() or hooks_json_path.is_symlink():
        _, err = read_json_object(hooks_json_path)
        if err is not None:
            errors.append((hooks_json_path, err))

    for style_md in sorted(plugin_dir.glob("output-styles/*.md")):
        errors.extend(
            check_frontmatter_file(
                style_md,
                require_single_line_description=False,
            )
        )

    return errors


def check_repo(root: Path) -> list[tuple[Path, str]]:
    marketplace_path = root / ".claude-plugin" / "marketplace.json"
    if not marketplace_path.is_file():
        return [(marketplace_path, "marketplace.json が無い")]

    marketplace, err = read_json_object(marketplace_path)
    if err is not None:
        return [(marketplace_path, err)]
    assert marketplace is not None

    plugins = marketplace.get("plugins")
    if not isinstance(plugins, list):
        return [(marketplace_path, "plugins が配列ではない")]

    errors: list[tuple[Path, str]] = []
    seen_names: set[str] = set()
    unique_names: list[str] = []

    for idx, entry in enumerate(plugins):
        if not isinstance(entry, dict):
            errors.append((marketplace_path, f"plugins[{idx}] がオブジェクトではない"))
            continue

        name = entry.get("name")
        source = entry.get("source")
        if not isinstance(name, str) or not name.strip():
            errors.append((marketplace_path, f"plugins[{idx}] に name が無い"))
            continue
        if name in seen_names:
            errors.append((marketplace_path, f"plugin 名 '{name}' が重複している"))
        else:
            seen_names.add(name)
            unique_names.append(name)

        if not isinstance(source, str) or not source.strip():
            errors.append((marketplace_path, f"plugin '{name}' に source が無い"))
            continue

        plugin_dir = root / Path(source)
        if not plugin_dir.is_dir():
            errors.append((plugin_dir, f"plugin '{name}' の source フォルダが無い"))
            continue

        errors.extend(check_plugin_dir(plugin_dir, name))

    sorted_names = sorted(unique_names)
    for idx, shorter in enumerate(sorted_names):
        for longer in sorted_names[idx + 1 :]:
            if longer.startswith(shorter):
                errors.append(
                    (
                        marketplace_path,
                        f"plugin 名 '{shorter}' が '{longer}' の先頭部分になっている",
                    )
                )

    return errors


def main() -> int:
    errors = check_repo(Path("."))
    for path, reason in errors:
        print(f"{path.as_posix()}: {reason}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
