#!/usr/bin/env python
"""Set pkgver and the versions of the bundled sdists to what upstream pins.

Usage: sync-pins.py VERSION [PKGBUILD]

VERSION is the browser-use release to package. Every other PyPI sdist in the
PKGBUILD's ``source`` array is a bundled dependency; its version is taken
from the exact (``==``) pin in the PyPI metadata of browser-use VERSION, or
of a bundled dependency resolved before it (cdp-use and fetch-use are pinned
by browser-harness, pydantic-graph by pydantic-ai-slim).

Exits non-zero, leaving the PKGBUILD untouched, when a bundled sdist has no
exact pin: that needs a human. A dependency upstream newly added is not
handled here either; check-deps.py reports it after the build.
"""

import json
import re
import sys
import time
from pathlib import Path
from urllib.request import urlopen

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

# .../source/<initial>/<name>/<name>-<version>.tar.gz, where <version> is a
# literal or a $variable. browser-use's own entry ($_pyname) does not match.
SOURCE_RE = re.compile(r'/source/\w/(?P<name>\w+)/(?P=name)-(?P<ver>[^/"]+)\.tar\.gz')


def exact_pins(name: str, version: str) -> dict[str, str]:
    """The ``==`` pins that release ``version`` of ``name`` has on Linux, by canonical name."""
    url = f'https://pypi.org/pypi/{name}/{version}/json'
    for attempt in range(5):
        try:
            with urlopen(url, timeout=30) as response:
                info = json.load(response)['info']
            break
        except OSError:
            if attempt == 4:
                raise
            time.sleep(5)
    pins = {}
    for req in map(Requirement, info['requires_dist'] or []):
        if req.marker and not req.marker.evaluate({'extra': ''}):
            continue
        specs = list(req.specifier)
        if len(specs) == 1 and specs[0].operator == '==' and '*' not in specs[0].version:
            pins[canonicalize_name(req.name)] = specs[0].version
    return pins


def main(version: str, pkgbuild: Path) -> int:
    text = pkgbuild.read_text()
    bundled = {canonicalize_name(m['name']): m for m in SOURCE_RE.finditer(text)}

    pins = exact_pins('browser-use', version)
    resolved: dict[str, str] = {}
    while todo := [name for name in bundled if name in pins and name not in resolved]:
        for name in todo:
            resolved[name] = pins[name]
            for dep, pin in exact_pins(name, pins[name]).items():
                pins.setdefault(dep, pin)
    if missing := sorted(set(bundled) - set(resolved)):
        print(f'error: no exact upstream pin found for bundled {", ".join(missing)}', file=sys.stderr)
        return 1

    text = re.sub(r'^pkgver=.*', f'pkgver={version}', text, flags=re.M)
    text = re.sub(r'^pkgrel=.*', 'pkgrel=1', text, flags=re.M)
    variables: dict[str, str] = {}
    for name, match in bundled.items():
        old, new = match['ver'], resolved[name]
        if old.startswith('$'):
            var = old.strip('${}')
            if variables.setdefault(var, new) != new:
                print(f'error: ${var} is shared by sdists pinned to {variables[var]} and {new}', file=sys.stderr)
                return 1
            text, count = re.subn(rf'^{var}=.*', f'{var}={new}', text, flags=re.M)
            if count != 1:
                print(f'error: expected one {var}= line in {pkgbuild}, found {count}', file=sys.stderr)
                return 1
        else:
            text = text.replace(match[0], match[0].replace(f'-{old}.tar.gz', f'-{new}.tar.gz'))
        print(f'{name}: {new}')

    pkgbuild.write_text(text)
    return 0


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], Path(sys.argv[2] if len(sys.argv) == 3 else 'PKGBUILD')))
