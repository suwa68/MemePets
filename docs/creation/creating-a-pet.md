# Creating a pet

[Back to the project](../../README.md) · **English** · [繁體中文](creating-a-pet.zh-TW.md) · [日本語](creating-a-pet.ja.md)

Use your own pet ID in place of `paper-fox`. One language is enough for the proposal, design note, README entry and installation instructions.

## 1. Propose a character

Open a [new pet issue](https://github.com/suwa68/MemePets/issues/new?template=new-pet.yml) with a unique ID (lowercase letters, digits and single hyphens) and a signature gesture. Start with text if [artwork rights](../../ASSETS-LICENSE.md) are unresolved.

Submit a [full-body prototype](character-design.md) cleared for public review. **Wait for explicit maintainer approval before animating.** Then [set up your environment](../../CONTRIBUTING.md#set-up-and-test) and create `feature/paper-fox`.

## 2. Prepare the runtime

Put only `pet.json` and `spritesheet.webp` in `pets/paper-fox/`. Match `id` to the folder name and `spriteVersionNumber` to the [sheet format](contract.md).

```json
{
  "id": "paper-fox",
  "displayName": "Paper Fox",
  "description": "An origami fox that folds a paper star while Codex works.",
  "spriteVersionNumber": 1,
  "spritesheetPath": "spritesheet.webp"
}
```

If you have a finished transparent, static WebP, [skip to step 3](#3-credit-the-artist).

<details>
<summary>Assemble a sheet from PNG frames</summary>

Save aligned 192 × 208 transparent PNGs under `private/paper-fox/frames/`. Use the [state names and frame counts](contract.md#animation-rows) as your guide. Number each folder from zero in playback order, for example `idle/00.png` through `idle/05.png`.

Choose one command. Assembly replaces the destination after validation, so keep the approved original separately.

**v1** uses the nine animation folders without `look/`.

```sh
.venv/bin/python scripts/pet.py assemble --standard private/paper-fox/frames pets/paper-fox/spritesheet.webp
```

**v2** needs `spriteVersionNumber` set to `2` and 16 distinct directions in `look/00.png` through `look/15.png`, clockwise from the top. The tool adds the neutral pose.

```sh
.venv/bin/python scripts/pet.py assemble private/paper-fox/frames pets/paper-fox/spritesheet.webp
```

</details>

## 3. Credit the artist

Create `credits/paper-fox.json` with the artist's public name, the artwork source and the license.

```json
{
  "artist": "Artist Name",
  "source": "Original pixel art based on the artist's own origami fox design.",
  "license": "CC BY-NC 4.0",
  "licenseUrl": "https://creativecommons.org/licenses/by-nc/4.0/"
}
```

Only `CC BY-NC 4.0` can omit `licenseUrl`. For other terms, confirm the rights holder's permission and get maintainer review. Set `license` to the public name of the terms and `licenseUrl` to their HTTPS page. Use a stable link without credentials. The tools check the link format offline. A maintainer must verify what the terms allow.

For adaptations, credit the original work, retain required notices and add `"changes": "River redrew the waving gesture."` with the actual edits and contributor. Keep private references out of the file.

- Link the credit file and license from [Contributors](../../CONTRIBUTORS.md). Optional artist profiles go there.
- Add a [short design note](../designs/README.md#english) in `docs/designs/paper-fox/README.md`.
- In one [project README](../../README.md), list the pet and artist. Link to `pets/paper-fox/` and installation instructions in the same language. Give the folder and display names in those instructions.

## 4. Build and review

Run these commands from the project root after changing the sheet, name or credit.

```sh
.venv/bin/python scripts/pet.py gallery pets/paper-fox
.venv/bin/python scripts/pet.py check
.venv/bin/python -m unittest discover -s tests -v
```

`gallery` validates the package, rebuilds the nine WebPs in `previews/paper-fox/` and updates the lists in `previews/index.html` and `previews/compare.html`. Include these outputs in the PR.

Inspect each loop and any motion warnings in the [offline viewer](../../previews/index.html). The [tools guide](../development-tools/development-tools.md) covers stepping through frames and comparing drafts.

<details>
<summary>Optional checks and exports</summary>

- `.venv/bin/python scripts/pet.py validate pets/paper-fox` checks just this package.
- `.venv/bin/python scripts/pet.py preview pets/paper-fox` creates a standalone player at `build/paper-fox.html`.
- `.venv/bin/python scripts/pet.py package pets/paper-fox` creates a two-file install ZIP. The ZIP comment includes the artist, source, license, terms link and any changes. Preserve it when sharing.

</details>

## 5. Submit the change

Run the [isolated install check](../../CONTRIBUTING.md#isolated-install-check) with your ID. Link the approved prototype in your PR and report any untested Desktop behavior. Leave `private/`, `build/`, `output/` and test artwork out of Git.
