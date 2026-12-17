"""Compare a CK3 game or mod root with the toolkit. Only reads local files."""
import argparse
import json
import re
from pathlib import Path

FOLDERS = ("common/character_interactions", "common/decisions", "common/modifiers", "common/script_values",
           "common/scripted_effects", "common/scripted_guis", "common/scripted_triggers",
           "events", "localization", "gui")
KEY = re.compile(rb"^\s*([A-Za-z0-9_.:-]+)\s*=\s*\{", re.M)
LOC = re.compile(rb"^\s*([A-Za-z0-9_.-]+)\s*:\s*\d*\s*" + b'"', re.M)
WINDOW = re.compile(rb'\bwindow\s*=\s*\{\s*name\s*=\s*"([^"]+)"')


def read_keys(folder, kind):
    keys = set()
    suffix, pattern = (".gui", WINDOW) if kind == "gui" else (
        (".yml", LOC) if kind == "localization" else (".txt", KEY))
    for path in (folder / kind).rglob("*" + suffix):
        data = path.read_bytes().removeprefix(b"\xef\xbb\xbf")
        if b"wz" not in data and b"WZ" not in data:
            continue
        names = pattern.findall(data)
        if kind == "gui":
            names += re.findall(rb"\b(?:template|type|types|blockoverride)\s+([A-Za-z0-9_]+)", data)
        if kind == "events":
            names += re.findall(rb"^\s*namespace\s*=\s*([A-Za-z0-9_]+)", data, re.M)
        for raw in names:
            if re.match(rb"^wz(?:sy|[0-9]+)_", raw, re.I):
                keys.add(raw.decode("utf-8"))
    return keys


def compare(source, target):
    if not target.is_dir() or not any((target / kind).is_dir() for kind in FOLDERS):
        raise ValueError("Select the game/ directory or an unpacked mod directory.")
    paths = [p.relative_to(source) for p in source.rglob("*")
             if p.is_file() and p.name != "descriptor.mod"]
    groups = {k: read_keys(source, k) for k in FOLDERS}
    matches = {k: sorted(v & read_keys(target, k)) for k, v in groups.items()}
    return {
        "paths_checked": len(paths),
        "same_paths": sorted(k.as_posix() for k in paths if (target / k).is_file()),
        "toolkit_keys": {k: len(v) for k, v in groups.items()},
        "same_keys": {k: v for k, v in matches.items() if v},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    options = parser.parse_args()
    root = Path(__file__).resolve().parents[1] / "mod/wzsy_yanxue"
    print(json.dumps(compare(root, options.target), ensure_ascii=False, indent=2))
