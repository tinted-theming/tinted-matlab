from readAllSettings import get_settings_tree

import json

import tempfile

import argparse

import subprocess

from readAllSettings import find_settings_file


def parse_args():
    parser = argparse.ArgumentParser(description="Interactively diff matlab settings")
    parser.add_argument(
        "-R",
        "--release",
        help="Specify MATLAB release, otherwise latest installed release is used",
    )
    return parser.parse_args()


def _write_temp_files(settings_file, tmp1, tmp2):
    json.dump(get_settings_tree(settings_file), tmp1, indent=2, sort_keys=True)
    tmp1.flush()
    input("Change a setting in MATLAB then press enter...")
    json.dump(get_settings_tree(settings_file), tmp2, indent=2, sort_keys=True)
    tmp2.flush()


def main():
    args = parse_args()

    settings_file = find_settings_file(args.release)
    print(f"Using settings file: {settings_file}")

    tmp1 = tempfile.NamedTemporaryFile("wt")
    tmp2 = tempfile.NamedTemporaryFile("wt")
    try:
        _write_temp_files(settings_file, tmp1, tmp2)
        subprocess.run(["delta", tmp1.name, tmp2.name])
    finally:
        tmp1.close()
        tmp2.close()


if __name__ == "__main__":
    main()
