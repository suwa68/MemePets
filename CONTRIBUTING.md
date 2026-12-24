# Contributing

[Back to the project](README.md) · **English** · [繁體中文](docs/contributing/CONTRIBUTING.zh-TW.md) · [日本語](docs/contributing/CONTRIBUTING.ja.md)

**One language is enough.** Write issues, pull requests (PRs) and documentation in English, Traditional Chinese or Japanese. Merging does not require translations. You can answer the English [bug report](https://github.com/suwa68/MemePets/issues/new?template=bug-report.yml) and [feature request](https://github.com/suwa68/MemePets/issues/new?template=feature-request.yml) forms in any of the three languages.

## Choose a change

- **New pet.** [Propose a pet](https://github.com/suwa68/MemePets/issues/new?template=new-pet.yml) with a description or a public full-body prototype. Wait for approval before animating. See [Creating a pet](docs/creation/creating-a-pet.md) and the [design note template](docs/designs/README.md#english).
- **Existing pet.** Read its [design notes](docs/designs/) and discuss changes before redrawing approved art. Keep the original credit and describe edits in [`credits/<pet-id>.json`](docs/creation/creating-a-pet.md#3-credit-the-artist) and the PR.
- **Small fixes and translations.** Open a PR directly. For behavior changes, include a reproduction or test.

You can [preview and compare drafts](docs/development-tools/development-tools.md) in your browser without a terminal. For tool changes, see [how MemePets reads animations](docs/architecture/README.md).

## Rights and credit

Read the [code of conduct](CODE_OF_CONDUCT.md). You retain your rights. By submitting, you confirm you can share code, documentation and translations under [MIT](LICENSE) and finished sheets and previews, including edits, under [CC BY-NC 4.0](ASSETS-LICENSE.md).

Use original or authorized SFW art. Confirm adaptation and redistribution rights separately from design approval. If unsure, propose the idea in text only. Keep references, permissions, correspondence, prompts and working files private. Never upload original footage or recreate a real person's likeness.

## Set up and test

Fork the repository and branch from the latest `main`. Use `feature/<pet-id>` for pets or a short descriptive name for other changes. Write code and commit messages in English and follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/). For documentation only, skip to [opening a PR](#open-a-pull-request).

From the repository root, use Python 3.9+ and Pillow. On Windows, replace `python3` with `py` and `.venv/bin/python` with `.venv\Scripts\python.exe`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

For code changes, run both checks below. For a pet, [build its previews first](docs/creation/creating-a-pet.md#4-build-and-review).

```sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/pet.py check
```

`check` verifies packages, credits, design notes, previews, both pet pickers and the [timing tables](docs/creation/contract.md#animation-rows) without installing anything. If two PRs add pets, keep both sets of files and rerun `gallery` after updating your branch.

### Isolated install check

For package changes, test in a temporary `CODEX_HOME` first. Replace `yajuu-senpai` with your pet ID in this macOS/Linux example.

```sh
(
  set -e
  id=yajuu-senpai
  CODEX_HOME="$(mktemp -d)"
  export CODEX_HOME
  .venv/bin/python scripts/pet.py install "pets/$id"
  .venv/bin/python scripts/pet.py validate "$CODEX_HOME/pets/$id"
  .venv/bin/python scripts/pet.py uninstall "pets/$id"
  test ! -e "$CODEX_HOME/pets/$id"
  rmdir "$CODEX_HOME/pets" "$CODEX_HOME"
)
```

### Browser checks for the developer tools

With Playwright and Chromium installed, run `node tests/tools-browser.cjs` to test frame order, hover, synchronized playback, zoom, credits and narrow layouts offline.

### Optional local installer

After the isolated test, you can install in your own Codex home and [select your pet in Desktop](docs/install/install.md#show-your-pet).

- Install with `.venv/bin/python scripts/pet.py install pets/yajuu-senpai`. Existing folders are never overwritten.
- Switch to another pet before running `.venv/bin/python scripts/pet.py uninstall pets/yajuu-senpai`. Use the same source package. Removal stops if the installed contents differ.

## Open a pull request

1. Review `git status --short` and `git diff --cached --name-only`. Exclude private material, generated review pages, local QA files and test patterns.
2. Push to your fork and open one PR per topic against `main`. Link the issue and design approval when applicable. Include before and after previews for visible changes.
3. For code or pet changes, report automated checks, isolated installation and manual Desktop checks separately. Mark skipped checks as “not run”. Address CI and review feedback on the same branch.
