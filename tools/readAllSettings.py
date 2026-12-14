"""
Read Matlab settings tree from a .mlsettings file, including hidden settings.

Usage:

    python readAllSettings.py <path to .mlsettings file> [--json]

Options:

    --json: Output in json format. Default output is human friendly "pretty"
    format
"""

import json

import sys

import zipfile

import argparse

from pathlib import Path

from typing import Any

import os

def traverse_settings_tree(root: zipfile.Path) -> dict:
    assert root.is_dir()
    settings: dict[str, Any] = {}
    for child in root.iterdir():
        if child.is_dir():
            assert child.name not in ["settings", "attributes", "path"]
            settings[child.name] = traverse_settings_tree(child)
        elif child.is_file() and child.name == "settings.json":
            with child.open() as f:
                settings.update(json.load(f))
    return settings


def parse_args():
    parser = argparse.ArgumentParser(
        description="Read all settings from a Matlab mlsettings file."
    )
    parser.add_argument(
        "settings_file",
        help="Path to the zipped settings file containing the settings tree.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output the settings in JSON format.",
    )
    return parser.parse_args()


def find_settings_file(release: str | None = None):
    # For windows only...
    mathworks_user_data_dir = Path(os.environ["AppData"]) / "MathWorks" / "MATLAB"
    if not (mathworks_user_data_dir.exists() and mathworks_user_data_dir.is_dir()):
        print(f"No MATLAB user data found at '{mathworks_user_data_dir}'")
        sys.exit(1)

    if release is not None:
        release_user_data_dir = mathworks_user_data_dir / release.upper()
        if not (release_user_data_dir.exists() and release_user_data_dir.is_dir()):
            print(
                f"ERROR: Release user data folder not found at '{release_user_data_dir}'"
            )
            sys.exit(1)
    else:
        all_release_dirs = [d for d in mathworks_user_data_dir.iterdir() if d.is_dir()]
        if len(all_release_dirs) < 1:
            print(f"No MATLAB user data found at '{mathworks_user_data_dir}'")
            sys.exit(1)
        all_release_dirs.sort()
        release_user_data_dir = all_release_dirs[-1]

    settings_file = release_user_data_dir / "matlab.mlsettings"
    sys.stderr.write(f"Found settings file: {settings_file}\n")
    return settings_file


def output_pretty_settings(group: dict, indent: str):
    print(f"{indent}(Path: {group['path']})")
    for setting in group["settings"]:
        print(f"{indent}{setting['name']}: {setting['value']}")


def output_pretty(settings_tree: dict, indent_level: int = 0):
    assert isinstance(settings_tree, dict)
    indent = "  " * indent_level
    for key, value in settings_tree.items():
        if isinstance(value, dict) and key not in ["attributes", "settings"]:
            print(f"\n{indent}[{key}]")
            if "settings" in value:
                output_pretty_settings(value, indent + "  ")
            output_pretty(value, indent_level + 1)


def output_json(settings_tree: dict):
    print(json.dumps(settings_tree, indent=2, sort_keys=True))

def get_settings_tree(settings_file):
    with zipfile.ZipFile(settings_file, "r") as z:
        root = zipfile.Path(z, "fsroot/settingstree/")
        if not (root.exists() and root.is_dir()):
            print("No settings tree found in the provided file.", file=sys.stderr)
            sys.exit(1)
        settings_tree = traverse_settings_tree(root)

    return settings_tree


def main():
    args = parse_args()
    if args.settings_file:
        settings_file = args.settings_file
    else:
        settings_file = find_settings_file()

    settings_tree = get_settings_tree(settings_file)

    if args.json:
        output_json(settings_tree)
    else:
        output_pretty(settings_tree)


if __name__ == "__main__":
    main()
