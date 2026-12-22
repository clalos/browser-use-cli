# browser-use-cli

[![AUR version](https://img.shields.io/aur/version/browser-use-cli?logo=archlinux&color=1793d1)](https://aur.archlinux.org/packages/browser-use-cli)
[![AUR votes](https://img.shields.io/aur/votes/browser-use-cli)](https://aur.archlinux.org/packages/browser-use-cli)

> Arch Linux (AUR) package for the [browser-use](https://github.com/browser-use/browser-use) CLI.

This repository is the source for the [`browser-use-cli`](https://aur.archlinux.org/packages/browser-use-cli) AUR package.

## Installation

**Using an AUR helper:**

```bash
paru -S browser-use-cli
# or
yay -S browser-use-cli
```

**Manually:**

```bash
git clone https://aur.archlinux.org/browser-use-cli.git
cd browser-use-cli
makepkg -si
```

## What it provides

The package installs the `browser-use` CLI and its aliases (`browseruse`, and the deprecated `browser-use-tui`) for fast, persistent browser automation from the terminal.

The Python dependencies that are packaged in neither the official Arch repos nor the AUR (browser-harness, cdp-use, fetch-use, pydantic-ai-slim and pydantic-graph) are bundled in the package. One dependency, `python-uuid7`, comes from the AUR; an AUR helper installs it automatically.

## Updates

A [GitHub Actions workflow](.github/workflows/update-aur.yml) checks weekly for new upstream releases on PyPI and automatically syncs the PKGBUILD and pushes to AUR. A release is only picked up once it has been on PyPI for 7 days (`ci/pick-version.py`), so that a malicious one has time to be noticed and pulled. A manual run can change that with the `min_age_days` input.

The workflow has three jobs:

1. `prepare` updates the version, the bundled dependency versions (`ci/sync-pins.py`) and the checksums, regenerates `.SRCINFO`, and records the hashes of both files. It runs no third-party code.
2. `build` builds the package in an Arch Linux container, checks that every Python dependency declared by the built package is either bundled or listed in the PKGBUILD (`ci/check-deps.py`), and runs the installed CLI. It has no access to secrets, and nothing it produces is published.
3. `deploy` checks the files against the hashes from `prepare`, then pushes them to this repository and to the AUR.

`prepare` and `build` also run on every push and pull request. The workflow fails when upstream adds a dependency or stops pinning a bundled one, so those changes need a manual PKGBUILD update.

## Contributing

Open issues and PRs on [GitHub](https://github.com/clalos/browser-use-cli). For package-specific discussion, see the [AUR comments](https://aur.archlinux.org/packages/browser-use-cli).

## License

The PKGBUILD is provided under the terms of the packaged software's [MIT License](https://github.com/browser-use/browser-use/blob/main/LICENSE).
