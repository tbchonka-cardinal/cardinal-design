# cardinal-design

The shared, CSS-only design system for CardinalCore apps. The package owns the
versioned CSS and showcase; consumers pin a released git tag or vendor a
specific file. See [README.md](README.md) for the class reference and
consumption patterns.

## Load-bearing rules

- `cardinal.css` imports `tokens.css`, then `components.css`; there is no build
  step or JavaScript package.
- Consumers use a git tag, never `main`. A tag must be pushed before a
  jsDelivr URL is given to a consumer; verify the CDN pin before bumping an app.
- `tokens.css` is the token source of truth, including the `.cds-dark` scope.
  TopLeaseMap vendors it and must re-copy the whole file on a tag bump.
- `components.css` contains the shared `cds-*` grammar. TopLeaseMap vendors
  its Card section as `src/cardinal-cards.css` when its repo guidance requires it.
- [SURFACES.md](SURFACES.md) says which fill, edge, text and hover go together.
  Read it before styling anything, and update it with the tokens it names.
- Test any visible change against the `design-review` skill in the CardinalCore
  repository, and give the result in the pull request. It wins over the rules here.
- Run `python docs/superpowers/tools/contrast.py` for palette changes; it must
  exit 0. It tests text, outlines and marks on every surface in both modes.

The dark-scope rationale is in
`docs/superpowers/specs/2026-08-25-dark-scope-v6-design.md`. Current package
priorities are maintained by the workspace and consuming repos.
