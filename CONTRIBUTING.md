# Contributing

[Back to the project](README.md) · **English** · [繁體中文](docs/contributing/CONTRIBUTING.zh-TW.md) · [日本語](docs/contributing/CONTRIBUTING.ja.md)

**One language is enough.** Write issues, pull requests (PRs) and documentation in English, Traditional Chinese or Japanese. Merging does not require translations. You can answer the English [bug report](https://github.com/suwa68/MemePets/issues/new?template=bug-report.yml) and [feature request](https://github.com/suwa68/MemePets/issues/new?template=feature-request.yml) forms in any of the three languages.

## Choose a change

- **New pet.** [Propose a pet](https://github.com/suwa68/MemePets/issues/new?template=new-pet.yml) with a description or a public full-body prototype. Wait for approval before animating. See [Creating a pet](docs/creation/creating-a-pet.md) and the [design note template](docs/designs/README.md#english).
- **Existing pet.** Read its [design notes](docs/designs/) and discuss changes before redrawing approved art. Keep the original credit and describe edits in [`credits/<pet-id>.json`](docs/creation/creating-a-pet.md#3-credit-the-artist) and the PR.
- **Small fixes and translations.** Open a PR directly. For behavior changes, include a reproduction or test.

You can [preview and compare drafts](docs/development-tools/development-tools.md) in your browser without a terminal. For tool changes, see [how MemePets reads animations](docs/architecture/README.md).

## Rights and credit

Read the [code of conduct](CODE_OF_CONDUCT.md). You retain your rights. Contribute code, documentation and translations under [MIT](LICENSE). For each pet, confirm that you can adapt the source and distribute the finished sheet, previews and edits under the [artwork terms](ASSETS-LICENSE.md) in its credit file. Design approval is separate from permission to publish.

Use only original or authorized artwork that is safe for work. The same review applies to new and existing pets, including Yajuu Senpai. Existing licenses remain in effect.

- **Original characters and original animal memes** default to CC BY-NC 4.0 when you hold all necessary rights.
- **Third-party characters** must follow the rights holder's terms. For any alternative license, request maintainer review and link to the public terms in the credit file.
- **Stylized memes inspired by real people** need individual review. [Ask how to contact a maintainer privately](RIGHTS.md) to confirm the basis for adaptation and publication. Never recreate a real person's likeness.

**If rights are unclear, propose the idea in text only.** Keep references, permission records, correspondence, prompts and working files private. Do not upload photos or footage of real people, deepfakes, personal information or sexual, degrading or harassing content.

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
