# Contributing to a11y-audit

## Adding a check
1. Add the check in `results()` in `scripts/check_a11y.py`. Use `tally()` for a list of offending elements, or append one `(status, message)` tuple for a single condition.
2. Start the message with the success criterion number, for example `2.4.7 visible focus: ...`. A check with no criterion is not accepted.
3. If the check reads a new attribute or tag, collect it in `Audit.handle_starttag` and keep the list on the `Audit` object, not in `results()`.
4. Add the criterion to the table in `references/wcag22-aa-map.md` with what the checker covers and what a browser must still test.
5. Add a before and after entry to `references/fix-patterns.md`.

## Adding a colour name or role
- Named colours go in the `NAMED` dictionary, with their sRGB values. Do not add a name whose value you have not checked.
- Roles go in the `ROLES` set. Only WAI-ARIA 1.2 roles that can be used on a live element belong there.

## Testing the checker
```sh
python -I scripts/check_a11y.py scripts/examples/good.html
python -I scripts/check_a11y.py scripts/examples/bad.html
```
The good sample must score 100 with no FAIL. The bad sample must show FAIL lines for language, title, alt, labels, names, focus order, click handlers, aria-hidden, the 4.5:1 contrast case and blink. Recompute any contrast value you add to a sample with the formula in `references/contrast-and-motion.md`.

## Style
Plain words. No em or en dashes. Samples use invented copy and example.com style URLs. No company, product or personal names.
