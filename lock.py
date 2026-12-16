"""Sync release-tag workspace versions and reject external dependency changes."""
from pathlib import Path
import subprocess
import sys
import tomllib


def external_packages():
    packages = tomllib.loads(Path('Cargo.lock').read_text('utf-8'))['package']
    return sorted((p['name'], p['version'], p['source'], p.get('checksum', ''))
                  for p in packages if 'source' in p)


version, toolchain = sys.argv[1:]
workspace = tomllib.loads(Path('Cargo.toml').read_text('utf-8'))['workspace']
if workspace['package']['version'] != version:
    sys.exit('Workspace version does not match the requested upstream release')
before = external_packages()
subprocess.run(['cargo', '+' + toolchain, 'metadata', '--format-version', '1',
                '--filter-platform', 'x86_64-pc-windows-msvc'],
               check=True, stdout=subprocess.DEVNULL)
if external_packages() != before:
    sys.exit('Third-party dependency lock changed')
print(f'Checked {len(before)} upstream dependency locks')
