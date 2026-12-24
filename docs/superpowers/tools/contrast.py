"""WCAG contrast for text, outlines and marks on every surface, light and .cds-dark.

    python docs/superpowers/tools/contrast.py [tokens.css]

Values come from tokens.css, so a palette edit is checked without touching
this file, and another palette with the same roles can be checked by path.

A pairing below its floor fails unless KNOWN_GAPS lists it. A listed gap that
gets worse, or that now passes, also fails, so the list only shrinks.
"""
import re
import sys
from pathlib import Path

TOKENS = Path(__file__).resolve().parents[3] / "tokens.css"

TEXT = 4.5      # WCAG 1.4.3
NONTEXT = 3.0   # WCAG 1.4.11

# Fills that carry text at rest, then the washes a row or control lays over them.
FILLS = ["--bg", "--bg-surface", "--paper-zebra", "--bg-raised", "--paper-3", "--gold-subtle"]
ROW_FILLS = ["--bg", "--bg-surface", "--paper-zebra"]
WASHES = ["--gold-wash", "--gold-tint"]
INKS = ["--text", "--text-soft", "--text-mute", "--accent-text", "--link-hover"]
FEEDBACK = ["success", "danger", "warning", "info"]

# (scope, foreground, ground): ratio today. Each awaits a color decision.
KNOWN_GAPS = {
    ("light", "--text-mute", "--paper-3"): 4.25,
    ("light", "--text-mute", "--bg + --gold-tint"): 4.30,
    ("light", "--text-mute", "--paper-zebra + --gold-tint"): 4.34,
    ("light", "--accent-text", "--paper-3"): 4.17,
    ("light", "--accent-text", "--bg + --gold-tint"): 4.22,
    ("light", "--accent-text", "--bg-surface + --gold-tint"): 4.48,
    ("light", "--accent-text", "--paper-zebra + --gold-tint"): 4.26,
    ("light", "--border-strong", "--bg"): 1.66,
    ("light", "--border-strong", "--bg-surface"): 1.77,
    ("dark", "--text-mute", "--bg-surface + --gold-tint"): 4.03,
    ("dark", "--text-mute", "--paper-zebra + --gold-tint"): 3.65,
    ("dark", "--border-strong", "--bg"): 2.30,
    ("dark", "--border-strong", "--bg-surface"): 2.06,
}


def declarations(css, selector):
    body = re.search(r"(?m)^" + re.escape(selector) + r"\s*\{([^}]*)\}", css)
    if not body:
        raise SystemExit(f"no {selector} block found")
    return dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", body[1]))


def load(path):
    css = re.sub(r"/\*.*?\*/", "", Path(path).read_text(encoding="utf-8"), flags=re.S)
    # The paper-noise data URLs hold semicolons that would split a declaration.
    css = re.sub(r'url\("[^"]*"\)', "none", css)
    light = declarations(css, ":root")
    return {"light": light, "dark": {**light, **declarations(css, ".cds-dark")}}


def color(tokens, name, under=None):
    """Resolve a token to rgb, laying an rgba() value over `under`."""
    value = tokens[name].strip()
    while (ref := re.fullmatch(r"var\((--[\w-]+)\)", value)):
        value = tokens[ref[1]].strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        return [int(value[i:i + 2], 16) for i in (1, 3, 5)]
    rgba = re.fullmatch(r"rgba\(([^)]+)\)", value)
    if rgba and under:
        r, g, b, a = (float(n) for n in rgba[1].split(","))
        return [c * a + u * (1 - a) for c, u in zip((r, g, b), under)]
    raise SystemExit(f"{name}: cannot read {value!r} as a color")


def luminance(rgb):
    def linear(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = map(linear, rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


def pairings(t):
    """Yield (foreground, ground, ratio, floor) for one scope."""
    fills = {name: color(t, name) for name in FILLS}
    grounds = dict(fills)
    for base in ROW_FILLS:
        for wash in WASHES:
            grounds[f"{base} + {wash}"] = color(t, wash, fills[base])
    for ground, rgb in grounds.items():
        for ink in INKS:
            yield ink, ground, ratio(color(t, ink), rgb), TEXT
    for tone in FEEDBACK:
        for ground in (f"--{tone}-bg", "--bg-surface", "--bg"):
            yield f"--{tone}-text", ground, ratio(color(t, f"--{tone}-text"), color(t, ground)), TEXT
    # Ink on brass and white on brick hold one value in both scopes.
    for fg, bg in (("--n-900", "--brass-500"), ("--n-900", "--brass-400"),
                   ("--n-50", "--imperial"), ("--n-0", "--brick")):
        yield fg, bg, ratio(color(t, fg), color(t, bg)), TEXT
    for ground in ("--bg", "--bg-surface", "--bg-raised"):
        yield "--focus", ground, ratio(color(t, "--focus"), color(t, ground)), NONTEXT
    # The outline is all that shows where an empty field is.
    for ground in ("--bg", "--bg-surface"):
        yield "--border-strong", ground, ratio(color(t, "--border-strong"), color(t, ground)), NONTEXT
    for dot in FEEDBACK:
        yield f"--status-{dot}", "--bg-surface", ratio(color(t, f"--status-{dot}"), fills["--bg-surface"]), NONTEXT
    for mark in ("--ink-blue", "--moss", "--data-amber", "--data-crimson"):
        yield mark, "--bg-surface", ratio(color(t, mark), fills["--bg-surface"]), NONTEXT


def main(path):
    # Known gaps describe this package's palette, not one passed in by path.
    known = KNOWN_GAPS if Path(path).resolve() == TOKENS else {}
    failed = checked = gaps = 0
    for scope, tokens in load(path).items():
        for fg, bg, r, floor in pairings(tokens):
            checked += 1
            gap = known.get((scope, fg, bg))
            name = f"{scope}: {fg} on {bg}: {r:.2f} (floor {floor})"
            if r >= floor and gap is None:
                continue
            if r >= floor:
                print(f"FIXED  {name}. Remove it from KNOWN_GAPS.")
                failed += 1
            elif gap is not None and r >= gap - 0.01:
                print(f"GAP    {name}")
                gaps += 1
            else:
                print(f"FAIL   {name}")
                failed += 1
    print(f"{checked} pairings checked, {gaps} known gaps, {failed} to fix")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else TOKENS))
