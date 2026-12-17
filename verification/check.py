"""Check the local evidence inventory, build inputs and optional release artifacts."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

directory = Path(__file__).resolve().parent
root = directory.parent


def read(name):
    return json.loads((directory / name).read_text(encoding="utf-8"))


def verify(base, records):
    for name, digest in records.items():
        path = (base / name).resolve()
        if not path.is_relative_to(base.resolve()) or not path.is_file():
            raise SystemExit(f"Missing or invalid file: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"SHA-256 mismatch: {name}")
    print("SHA-256 OK:", len(records), "files")


data = read("build.json")
verify(root, read("evidence.json")["sha256"])
verify(root, data["source_sha256"])
spec = json.loads((root / "release.json").read_text(encoding="utf-8"))
members = spec["mod"]["order"]
on_disk = {(p.relative_to(root / "mod")).as_posix() for p in (root / "mod").rglob("*") if p.is_file()}
if len(members) != len(on_disk) or set(members) != on_disk:
    raise SystemExit("Unexpected package member or missing file in mod/")
if data["rebuilt_sha256"] != spec["sha256"] or data["tag"] != spec["tag"]:
    raise SystemExit("Recorded release does not match release.json")
for name, digest in data["rebuilt_sha256"].items():
    if digest != data["published_files"][name]["sha256"]:
        raise SystemExit(f"Recorded release mismatch: {name}")
if len(sys.argv) == 2:
    verify(Path(sys.argv[1]), data["rebuilt_sha256"])
    path = Path(sys.argv[1]) / spec["mod"]["file"]
    if path.stat().st_size != data["published_files"][path.name]["bytes"]:
        raise SystemExit("Unexpected archive size")
    with zipfile.ZipFile(path) as package:
        if package.testzip() or package.namelist() != members:
            raise SystemExit("Unexpected archive layout")
        for member in members:
            if package.read(member) != (root / "mod" / member).read_bytes():
                raise SystemExit(f"File mismatch in archive: {member}")
    print("ZIP OK:", len(members), "members")
elif len(sys.argv) > 2:
    raise SystemExit("Usage: python verification/check.py [build-output]")
print("OK:", data["tag"], data["source_ref"])

