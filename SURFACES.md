# Surfaces

Pick the surface first. It decides the fill, edge, text and hover. The same
names work in light and `.cds-dark`.

| Surface | Use it for | Fill | Edge | Hover on it |
|---|---|---|---|---|
| Page | The canvas behind everything | `--bg` | None | `--paper-3` |
| Card | Content on the page: cards, panels, fields | `--bg-surface` | `--ring`, plus `--shadow-sm` if it lifts | `--bg-raised` |
| Recessed | Header bands and toolbars inside a card | `--bg-raised` | None | `--paper-3` |
| Floating | Menus, popovers, dialogs | `--bg-surface` | `--ring` and `--shadow-lg` | `--bg-raised` |

## Rules

- **Hover must change the fill.** `--bg-raised` on a recessed band changes
  nothing, and on the page it barely shows.
- **Table rows** hover in `--gold-wash` and are selected in `--gold-tint`, on
  any fill.
- **One edge.** A ring is the border. Never add `border` to something that has
  a ring, and never put a ringed box inside another.
- **Fields** use `--ring-strong` at rest and `--focus` when focused. A fill
  alone does not show focus.
- **`--paper-3` is a state**, for hover and pressed. Text on it is `--text` or
  `--text-soft`.
- **On a selected row**, text is `--text` or `--text-soft`.
- **Text:** `--text` for values, `--text-soft` for supporting words,
  `--text-mute` for captions, `--accent-text` for links and actions.
- **Feedback** text goes on its own tint, a card or the page:
  `--danger-text` on `--danger-bg`.
- **Use roles, never ramp steps** (`--n-*`, `--dk-*`, `--brass-*`). A ramp step
  does not follow the dark scope or another palette.

## Before you copy an example

Older screens break some of these rules. When existing code disagrees with this
table, follow the table. Look at the result at rest, hovered and focused, in
each mode the screen uses.

A new palette passes when
`python docs/superpowers/tools/contrast.py path/to/tokens.css` exits 0.
