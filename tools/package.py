"""Build deterministic preview ZIPs using an explicit, reviewed file list."""
import hashlib
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SENSITIVE = re.compile(
    r'/Users/|/home/|[A-Za-z]:\\Users\\|-----BEGIN [A-Z ]*PRIVATE KEY-----|'
    r'\b(?:AKIA[A-Z0-9]{16}|gh[pousr]_[A-Za-z0-9]{30,}|sk-[a-zA-Z0-9_-]{24,})|'
    r'(?i:(?:password|api[_-]?key|access[_-]?token)\s*[:=]\s*["\x27]?[\w./+-]{12,})|'
    r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}')


def files():
    paths = {}
    for name in (ROOT / 'tools/files.txt').read_text().splitlines():
        path = ROOT / name
        if (name in paths or not path.is_file() or path.resolve() != path
                or not path.is_relative_to(ROOT) or '..' in path.parts
                or path.relative_to(ROOT).as_posix() != name):
            raise ValueError(f'Unsafe, duplicate or missing file: {name}')
        data = path.read_bytes()
        if name != 'tools/package.py' and SENSITIVE.search(data.decode('utf-8')):
            raise ValueError(f'Inspect potential sensitive material in {name}')
        paths[name] = data
    return paths


def build():
    version = (ROOT / 'VERSION').read_text().strip()
    if not re.fullmatch(r'\d+\.\d+\.\d+(-rc\.\d+)?', version):
        raise ValueError('Unexpected package version')
    inputs = files()
    dist = ROOT / 'dist'
    dist.mkdir(exist_ok=True)
    sums = []
    for flavor in ('team', 'skill'):
        stem = f'apple-compliance-{flavor}-{version}'
        output = dist / (stem + '.zip')
        with zipfile.ZipFile(output, 'w') as archive:
            for name, data in sorted(inputs.items()):
                if flavor == 'skill':
                    if not (name.startswith('skill/') or name in ('LICENSE', 'VERSION')):
                        continue
                    name = name.removeprefix('skill/')
                info = zipfile.ZipInfo('apple-compliance/' + name)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
        sums.append(hashlib.sha256(output.read_bytes()).hexdigest() + '  ' + output.name)
    (dist / f'SHA256SUMS-{version}').write_text('\n'.join(sums) + '\n')
    print('\n'.join(sums))


if __name__ == '__main__':
    build()
