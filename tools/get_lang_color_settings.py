import argparse

import json

from readAllSettings import get_settings_tree, find_settings_file

def parse_args():
    parser = argparse.ArgumentParser(
        description="Extract language-specific color settings from a matlab mlsettings file."
    )
    parser.add_argument(
        "settings_file",
        help="Path to the zipped settings file containing the settings tree (default: try to find automatically).",
        nargs="?",
    )
    return parser.parse_args()

def main():
    args = parse_args()

    if args.settings_file:
        settings_file = args.settings_file
    else:
        settings_file = find_settings_file()
    tree = get_settings_tree(settings_file)

    lang_settings = {}
    for lang, sgroup in tree["matlab"]["editor"]["language"].items():
        lang_settings[lang] = {}
        
        for setting in sgroup["settings"]:
            if setting["name"] == "SyntaxHighlightingColors":
                shl_colors_json = setting["value"]

        # replace escaped quotes
        shl_colors_json = shl_colors_json.replace('\\"', '"')

        # Remove leading and trailing quotes
        if len(shl_colors_json) >= 2:
            shl_colors_json = shl_colors_json[1:-1]
        if shl_colors_json == "":
            shl_colors_json = "{}"

        shl_colors_decoded = json.loads(shl_colors_json.replace('\\"', '"'))
        lang_settings[lang] = shl_colors_decoded
    print(json.dumps(lang_settings, indent=2))
        

if __name__ == "__main__":
    main()