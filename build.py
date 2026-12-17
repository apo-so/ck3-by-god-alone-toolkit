"""Build clean release artifacts from the checkout. Python 3.10+, standard library only."""
from pathlib import Path
import argparse
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parent
SPEC = json.loads((ROOT / 'release.json').read_text(encoding='utf-8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources(folder):
    entries = {}
    for path in sorted(folder.rglob('*')):
        if path.is_symlink():
            raise ValueError(f'Unexpected symlink in package: {path}')
        if path.is_file() and path.name not in {'.DS_Store', 'Thumbs.db'}:
            entries[path.relative_to(folder).as_posix()] = path
    return entries


def archive(paths, fmt, dest):
    # Preserve the release order, permissions, timestamps and compression.
    with zipfile.ZipFile(dest, 'w') as z:
        for key in dict.fromkeys([*fmt['order'], *sorted(paths)]):
            if key not in paths:
                continue
            item = zipfile.ZipInfo(key, tuple(fmt['dates'].get(key, fmt['date'])))
            item.create_system = 0
            item.external_attr = fmt['attr']
            z.writestr(item, paths[key].read_bytes(),
                       compress_type=zipfile.ZIP_DEFLATED, compresslevel=fmt['level'])
    with zipfile.ZipFile(dest) as z:
        if z.testzip() or set(z.namelist()) != set(paths):
            raise ValueError(f'Invalid ZIP: {dest.name}')
        for key, f in paths.items():
            if z.read(key) != f.read_bytes():
                raise ValueError(f'Cannot reproduce {key}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / 'dist')
    parser.add_argument('--verify', action='store_true', help='Check against the unmodified release')
    args = parser.parse_args()
    out = args.out.resolve()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        parser.error('Use an empty output folder, e.g. --out dist-2')
    mod = sources(ROOT / 'mod')
    fmt = SPEC['mod']
    if not (ROOT / 'mod/wzsy_yanxue.mod').is_file() or not (ROOT / 'mod/wzsy_yanxue/descriptor.mod').is_file():
        parser.error('Both CK3 descriptors must be present')
    if Path(fmt['file']).name != fmt['file'] or set(SPEC['sha256']) != {fmt['file']}:
        parser.error('Invalid output filename in release.json')
    if args.verify and (set(mod) != set(fmt['order']) or len(mod) != len(fmt['order'])):
        parser.error('Package membership differs from release.json')
    if out.is_relative_to(ROOT / 'mod'):
        parser.error('Output folder must be separate from mod/')
    out.mkdir(exist_ok=True, parents=True)
    archive(mod, fmt, out / fmt['file'])
    for file, expected in SPEC['sha256'].items():
        sha = digest(out / file)
        print(sha, file)
        if args.verify and sha != expected:
            raise SystemExit('SHA-256 differs. Check the source revision and Python/zlib build.')


if __name__ == '__main__':
    main()

