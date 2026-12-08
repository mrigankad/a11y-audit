<p align="center"><img src="assets/logo.png" width="88" alt="a11y-audit logo"></p>
<h1 align="center">a11y-audit</h1>
<p align="center">Audits a web page against WCAG 2.2 AA: landmarks, labels, keyboard and focus, computed contrast, each finding with its criterion.</p>
<p align="center"><a href="https://github.com/mrigankad/a11y-audit/releases"><img src="https://img.shields.io/github/v/release/mrigankad/a11y-audit?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="a11y-audit"></p>
## What it does
Audits a web page against WCAG 2.2 AA: landmarks and headings, alt text, form labels, keyboard access and visible focus, computed contrast, target size, ARIA use, motion and reduced motion, and the language attribute. Every finding cites its success criterion, the element, the evidence and the fix. A checker parses the HTML and prints OK, WARN and FAIL lines with a score. Use when someone says "accessibility audit", "a11y", "WCAG", "AA compliance", "screen reader problems", "contrast check", "keyboard navigation", or asks whether a page is accessible.

## How it works
1. **Scope gate.** Name the URL or file, the state, the viewport width, the browser, and the top three user flows. Stop and ask when the page needs a login and no test account is given.
2. **Save the rendered DOM.** In the browser, copy `document.documentElement.outerHTML` to a file, for example `page.html`. Keep the stylesheet notes separate, because the checker does not read external CSS.
3. **Run the checker.** `python -I scripts/check_a11y.py page.html`. Read every FAIL and WARN, and note the line numbers.
4. **Walk the criteria** in `references/wcag22-aa-map.md`. For each row the checker does not cover, add a manual item with its test.
5. **Run the manual set.** Keyboard walk, 200 percent zoom, reduced motion on, and a screen reader pass over the top three flows. Write what you saw, with the element and the step.
6. **Choose the fix** for each finding from `references/fix-patterns.md`, and write it in the findings table with the criterion, element, evidence and owner.
7. **Check and fix.** Apply the fixes, save the DOM again, and rerun the checker. Repeat until there is no FAIL and the score is at least 90. Explain each WARN you keep.
8. **Return** the findings table, the checker output, the manual results and the status line.

## Install
```sh
git clone https://github.com/mrigankad/a11y-audit ~/.claude/skills/a11y-audit
```
Restart Claude Code, then ask for it by name or run `/a11y-audit`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/check_a11y.py scripts/examples/bad.html
```

## The rules (17)
| # | Rule |
|---|---|
| 1 | Scope before scoring |
| 2 | Audit the rendered DOM, not the template |
| 3 | Cite the criterion on every line |
| 4 | Decide alt text by purpose |
| 5 | A label is text tied to the field |
| 6 | Heading levels follow the outline |
| 7 | Native elements first |
| 8 | Focus must stay visible |
| 9 | Contrast is a ratio, not a feeling |
| 10 | Target size is 24 CSS pixels |
| 11 | Blink, marquee and autoplay are failures |
| 12 | Reduced motion is a practice, not a pass |
| 13 | ARIA repairs the markup, it does not replace it |
| 14 | Say what the checker cannot see |
| 15 | The manual set runs on the top three flows |
| 16 | Errors are named in text and announced |
| 17 | The language of each part is marked |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/contrast-and-motion.md` | contrast and motion |
| `references/fix-patterns.md` | fix patterns |
| `references/wcag22-aa-map.md` | wcag22 aa map |
| `scripts/check_a11y.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
