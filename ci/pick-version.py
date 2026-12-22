#!/usr/bin/env python
"""Print the newest upstream release that is old enough to package.

Usage: pick-version.py [--min-age-days N]

The cooldown gives PyPI and upstream time to notice and pull a malicious
release before it is packaged. A release qualifies when it:

* is not a pre-release or development release,
* has an sdist and no yanked files, and
* had its last file uploaded at least N days ago (a file added later to an
  old release restarts the wait).

Exits non-zero when no release qualifies.
"""

import argparse
import json
import sys
import time
from datetime import UTC, datetime, timedelta
from urllib.request import urlopen

from packaging.version import InvalidVersion, Version


def fetch_releases() -> dict[str, list[dict]]:
    """The files of every release of browser-use on PyPI, by version."""
    url = 'https://pypi.org/pypi/browser-use/json'
    for attempt in range(5):
        try:
            with urlopen(url, timeout=30) as response:
                return json.load(response)['releases']
        except OSError:
            if attempt == 4:
                raise
            time.sleep(5)
    raise AssertionError('unreachable')


def qualifies(version: str, files: list[dict], min_age: timedelta) -> bool:
    """Whether the release ``version``, made of ``files``, may be packaged."""
    try:
        if Version(version).is_prerelease:  # also true for .dev releases
            return False
    except InvalidVersion:
        return False
    if any(file['yanked'] for file in files):
        return False
    if not any(file['packagetype'] == 'sdist' for file in files):
        return False
    uploaded = max(datetime.fromisoformat(file['upload_time_iso_8601']) for file in files)
    return datetime.now(UTC) - uploaded >= min_age


def main(min_age_days: int) -> int:
    min_age = timedelta(days=min_age_days)
    releases = fetch_releases()
    candidates = [version for version, files in releases.items() if qualifies(version, files, min_age)]
    if not candidates:
        print(f'error: no release of browser-use is at least {min_age_days} days old and packageable', file=sys.stderr)
        return 1
    print(max(candidates, key=Version))
    return 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Print the newest upstream release that is old enough to package.')
    parser.add_argument('--min-age-days', type=int, default=7, metavar='N')
    args = parser.parse_args()
    sys.exit(main(args.min_age_days))
