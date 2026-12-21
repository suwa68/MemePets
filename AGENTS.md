# INMU Codex Pet

- Use English for code, technical documentation and Conventional Commits.
  Keep the default README in English and update its Traditional Chinese and
  Japanese translations together. Communicate with the maintainer in Traditional Chinese.
- Keep `main` stable. Work on `feature/<pet-id>` and keep changes scoped to the
  requested pet. Do not merge pull requests or publish releases without instruction.
- Only adapt SFW references supplied by the maintainer for this project.
  Never fetch original footage or reconstruct a real person's likeness.
  Keep sources, permissions and working files in ignored `private/<pet-id>/`.
  Check staged filenames and attribution before committing anything distributable.
- Show a full-body pixel-art prototype at desktop and native size. Wait for
  explicit visual approval before producing the animation rows. Draw distinct
  poses and preserve identity, scale and loop continuity.
- Check the installed Codex Desktop hatch-pet contract before changing the format.
  Keep only runtime files under `pets/<pet-id>/`. Keep previews and QA separate.
  Prefer a small offline toolchain. Never edit the app or replace other pets.
- Test against a temporary `CODEX_HOME` first. Report automated checks and
  manual Desktop verification separately. Never ship test patterns as pets.
