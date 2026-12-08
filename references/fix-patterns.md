# Fix patterns

One entry per finding the checker raises. Each entry gives the criterion, the markup that fails, the fix, and the check that proves it. Use the fix from here and keep the element and the line in the findings table.

## Image alternatives (1.1.1)
Before: `<img src="parcel.svg">`
After, informative image: `<img src="parcel.svg" alt="Parcel delivered">`
After, decorative image: `<img src="divider.svg" alt="">`. An empty alt is correct for a picture that adds nothing.
After, image inside a link: the alt describes the destination, for example `alt="Orders"`, because the link has no other name.
Proof: the image alt line reports 0 missing.

## Form labels (1.3.1, 3.3.2)
Before: `<label>Name</label> <input type="text" id="name">`. The label is not tied to the field.
After: `<label for="name">Name</label> <input type="text" id="name" autocomplete="name">`
Alternative when a visible label is not possible: `<input type="search" aria-label="Search orders">`. Prefer a visible label, because placeholder text is not a label.
Proof: the form labels line reports every field labelled.

## Link and button names (4.1.2, 2.4.4)
Before: `<button></button>` with only an icon inside.
After: `<button type="button" aria-label="Close banner"><svg aria-hidden="true">...</svg></button>`
Before: `<a href="/help"><img src="help.svg" alt=""></a>`. The link has no name.
After: `<a href="/help"><img src="help.svg" alt="Help with orders"></a>`, or `aria-label` on the link.
Proof: the link and button names line reports 0 unnamed.

## Heading structure (1.3.1)
Before: `<h1>` then `<h4>`, which skips two levels because the style was wanted.
After: `<h2>` with a class that sets the size: `<h2 class="text-lg">Track an order</h2>`.
Rule: choose the level from the outline, then size it with CSS. Do not choose the level from its look.
Proof: heading order line reports no skips.

## Landmarks (1.3.1, 2.4.1)
Before: content in `div` elements, with no `main`.
After: `<header>`, `<nav aria-label="Main">`, `<main>`, `<footer>`. Use one `main` per page.
Proof: landmarks line reports one main.

## Page language and title (3.1.1, 2.4.2)
Before: `<html>` with no `lang`, and a title of "Page".
After: `<html lang="en">`, and a title that names the page and the site, such as "Order status | Example Store".
Proof: language and title lines report OK.

## Focus order (2.4.3)
Before: `<button tabindex="3">`. Focus jumps out of reading order.
After: remove the tabindex, and move the element in the DOM if its place is wrong. Use `tabindex="0"` only on a custom control, and `tabindex="-1"` only for programmatic focus.
Proof: focus order line reports no positive tabindex.

## Click handlers on non-interactive elements (2.1.1, 4.1.2)
Before: `<div onclick="openMenu()">Open menu</div>`. No keyboard, no role, no name.
After: `<button type="button" onclick="openMenu()">Open menu</button>`
If a native element cannot be used: `<div role="button" tabindex="0" onkeydown="...">` with Enter and Space handled. The native button is the better choice in nearly every case.
Proof: click handlers line reports none.

## ARIA roles and aria-hidden (4.1.2)
Before: `<span role="banner">` used for a single visual element, which is a landmark misuse.
After: remove the role, or use the role the content actually has.
Before: `<button aria-hidden="true">Close</button>`. The button still takes focus but is hidden from assistive technology.
After: remove `aria-hidden`, or take the control out of the tab order with `tabindex="-1"` and `disabled` when it truly must be hidden.
Proof: ARIA roles and aria-hidden lines report OK.

## aria-labelledby targets (4.1.2)
Before: `<input aria-labelledby="missing-label">` with no element of that id.
After: give the id to the visible label, or remove `aria-labelledby` and use `<label for>`.
Proof: aria-labelledby targets line reports every reference resolves.

## Duplicate ids (1.3.1)
Before: two elements with `id="dup"`. Label and ARIA references point to the first one only.
After: unique ids, for example `dup-open` and `dup-closed`.
Proof: unique ids line reports none.

## Visible focus (2.4.7)
Before: `button, a { outline: none; }` with no replacement.
After: `:focus-visible { outline: 3px solid #1d4ed8; outline-offset: 2px; }`
Proof: visible focus line reports no outline removed without a replacement.

## Target size (2.5.8)
Before: `<button style="width: 12px; height: 12px">`
After: a 24 px minimum on the control, or spacing that gives a 24 px circle around it. Inline text links inside a sentence are exempt.
Proof: target size line reports no control under 24 px. This check reads inline styles only. Check stylesheet sizes in the browser.

## Moving content and autoplay (2.2.2, 1.4.2)
Before: `<marquee>` or `<blink>`. These cannot be paused.
After: a static text block, or a list with a pause control if the content must move.
Before: `<video autoplay>` with no control.
After: `<video controls>` with no autoplay, or a muted loop with a visible pause button.
Proof: moving content line reports none. Autoplay line reports none, or the WARN is kept with the reason.

## Contrast (1.4.3)
Before: `color: #777777; background-color: #ffffff` at 16 px. Ratio 4.48:1.
After: `color: #767676` on the same background. Ratio 4.54:1.
Proof: the contrast line for that element reads OK with the computed ratio.

## Reduced motion (2.3.3, AAA practice)
Before: `.card { transition: transform 300ms; }` with no media query.
After: add the reduced-motion block in `references/contrast-and-motion.md`.
Proof: reduced motion line reports a rule exists.

## Writing the findings table
One row per finding, one finding per criterion and element. Columns:
| ID | SC | Element | Severity | Evidence | Fix | Owner |
Evidence is the checker line, with the line number. Severity is FAIL, WARN or a manual item. The status line goes last: DONE when no FAIL remains and every WARN has a reason, DONE_WITH_CONCERNS when manual tests are still open, BLOCKED when the page cannot be loaded or parsed.
