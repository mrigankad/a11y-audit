# WCAG 2.2 AA map for this audit

Each row gives the success criterion (SC), its name, its level, what `check_a11y.py` checks in the markup, and what a person must test in a browser. The checker cannot see rendered focus, zoom, reflow or what a screen reader announces, so those rows always need a manual step.

| SC | Name | Level | Checker coverage | Manual test still needed |
|---|---|---|---|---|
| 1.1.1 | Non-text content | A | `img` without `alt`; alt that is a file name or over 150 characters; link and button names built from images | Alt text describes the purpose, not the picture |
| 1.3.1 | Info and relationships | A | Landmarks (one `main`), one `h1`, heading order, table `th`, duplicate `id`, label association | Table headers and data cells match in a screen reader |
| 1.3.5 | Identify input purpose | AA | Not checked by the script | Personal fields carry an `autocomplete` token |
| 1.4.2 | Audio control | A | `video` or `audio` with `autoplay` | Sound stops or can be paused within the page |
| 1.4.3 | Contrast (minimum) | AA | Inline colour and background pairs, computed with the WCAG formula, 4.5:1 or 3:1 for large text | Colours from stylesheets, images of text, hover and focus states |
| 1.4.11 | Non-text contrast | AA | Not checked | Borders of inputs and focus rings reach 3:1 against the background |
| 2.1.1 | Keyboard | A | `div` or `span` with `onclick` and no role or tabindex | Every control works from the keyboard alone |
| 2.2.2 | Pause, stop, hide | A | `blink`, `marquee`, autoplay media | Carousels and auto-updating content can be stopped |
| 2.3.3 | Animation from interactions | AAA | Animation or transition with no `prefers-reduced-motion` rule, reported as a WARN kept as practice | Motion stops when the reduce setting is on |
| 2.4.1 | Bypass blocks | A | One `main` as the skip target | A skip link works on the first Tab press |
| 2.4.2 | Page titled | A | `title` present and not empty | Title describes this page |
| 2.4.3 | Focus order | A | Positive `tabindex` values | Tab order follows the reading order |
| 2.4.4 | Link purpose (in context) | A | Links and buttons with no name at all | Link text makes sense out of context |
| 2.4.7 | Focus visible | AA | `outline: none` inline or in a stylesheet with no focus replacement | Focus ring is visible on every control in the browser |
| 2.4.11 | Focus not obscured (minimum) | AA | Not checked | Sticky headers do not cover the focused control |
| 2.5.8 | Target size (minimum) | AA | Inline width or height under 24 CSS px on controls | Real rendered size, with the spacing exception for inline links |
| 3.1.1 | Language of page | A | `lang` missing or empty; not a BCP 47 tag | Language of parts is set with `lang` where it differs |
| 3.1.2 | Language of parts | AA | Not checked | A passage in another language carries its own `lang` |
| 3.3.1 | Error identification | A | Not checked | An error is described in text, not only by colour |
| 3.3.2 | Labels or instructions | A | Form fields with no `label`, `aria-label`, `aria-labelledby` or `title` | Required fields and format hints are given in text |
| 4.1.2 | Name, role, value | A | Unknown ARIA roles; `aria-hidden` on focusable controls; `aria-labelledby` targets that do not exist; unnamed controls | Custom widgets expose state with a screen reader |
| 4.1.3 | Status messages | AA | Not checked | A status or error message reaches a screen reader without moving focus |

## Reading the status
- FAIL means the markup breaks the criterion for the element named. Fix it before release.
- WARN means a pattern that usually breaks the criterion, or a check the markup cannot settle alone. Decide and write one sentence.
- OK on a row means the markup shows no problem. It does not mean the criterion passes. Manual tests still apply.

## Why some rows are not in the checker
- Focus visibility and focus order at run time depend on the browser and on CSS the markup does not carry.
- Zoom and reflow (1.4.10) need a viewport at 320 CSS px. The script reads markup only.
- Consistent help (3.2.6) and accessible authentication (3.3.8) depend on flows across pages.
- Screen reader output, status messages (4.1.3) and live regions need a real assistive technology run.

## Manual test set
Run these after the checker, on the rendered page, at 100 percent and 200 percent zoom:
1. Tab through the page from the top. Note each stop, its visible focus, and whether a skip link appears first.
2. Operate every menu, dialog and form with the keyboard only. Escape closes dialogs, and focus returns to the opener.
3. Turn on reduced motion in the operating system. Confirm animation stops.
4. Read the page with a screen reader, headings list first, then the landmarks list.
5. Check contrast of the rendered colours with a colour picker. Stylesheet colours are the case the checker cannot resolve.
