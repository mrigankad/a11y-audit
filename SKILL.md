---
name: a11y-audit
description: |
  Audits a web page against WCAG 2.2 AA: landmarks and headings, alt text, form labels, keyboard access and visible focus, computed contrast, target size, ARIA use, motion and reduced motion, and the language attribute.
  Every finding cites its success criterion, the element, the evidence and the fix. A checker parses the HTML and prints OK, WARN and FAIL lines with a score.
  Use when someone says "accessibility audit", "a11y", "WCAG", "AA compliance", "screen reader problems", "contrast check", "keyboard navigation", or asks whether a page is accessible.
metadata:
  version: "1.0.0"
---

# Accessibility audit (WCAG 2.2 AA)

## Why it exists
Most accessibility failures are visible in the markup before anyone tests with a screen reader: an image with no alt, a field with only a placeholder, a div that acts as a button, a grey that fails on white. Each one blocks a user completely, and each one is cheap to fix when it is found early. An audit makes these failures a list with a criterion number, a line, and a fix, so the team can close them in one pass.

The markup cannot show everything. Focus order at run time, zoom, reflow and what a screen reader says need a browser. The audit therefore has two parts: the checker finds what the markup proves, and a short manual test covers what only a browser can show. The report says which part found each problem, and it never claims a pass for something nobody tested.

## Working rules
- Name the scope before the first finding: page, state (logged in or out), viewport, browser, and the rendered DOM it was read from.
- Every finding cites its success criterion number, for example 1.1.1 or 2.4.7. A finding with no criterion is an opinion.
- Contrast is computed. Eyeballing a grey is not a result. Give the two colours and the ratio.
- Markup is the evidence for the checker. The source template with placeholders is not the page, so audit the rendered DOM.
- A WARN is a decision. Keep it with one sentence on why, or fix it.
- Do not claim a pass for a manual test that was not run. Mark it open.

## How to work
1. **Scope gate.** Name the URL or file, the state, the viewport width, the browser, and the top three user flows. Stop and ask when the page needs a login and no test account is given.
2. **Save the rendered DOM.** In the browser, copy `document.documentElement.outerHTML` to a file, for example `page.html`. Keep the stylesheet notes separate, because the checker does not read external CSS.
3. **Run the checker.** `python -I scripts/check_a11y.py page.html`. Read every FAIL and WARN, and note the line numbers.
4. **Walk the criteria** in `references/wcag22-aa-map.md`. For each row the checker does not cover, add a manual item with its test.
5. **Run the manual set.** Keyboard walk, 200 percent zoom, reduced motion on, and a screen reader pass over the top three flows. Write what you saw, with the element and the step.
6. **Choose the fix** for each finding from `references/fix-patterns.md`, and write it in the findings table with the criterion, element, evidence and owner.
7. **Check and fix.** Apply the fixes, save the DOM again, and rerun the checker. Repeat until there is no FAIL and the score is at least 90. Explain each WARN you keep.
8. **Return** the findings table, the checker output, the manual results and the status line.

## Output spec
A findings document with these sections, in this order:
- **Scope**: page, state, viewport, browser, DOM source, date.
- **Summary**: counts of FAIL, WARN and manual open items, and the checker score.
- **Findings**: a table with the columns ID, SC, Element, Severity, Evidence, Fix, Owner.
- **Contrast**: each inline pair with its ratio and the threshold it needed.
- **Manual results**: keyboard, zoom, reduced motion and screen reader, each marked done or open.
- **Checker**: the OK, WARN and FAIL lines, and each WARN kept with the reason.
- **Status**: one line.

## 1. Scope before scoring
Before: "The homepage is mostly accessible, a few things to fix."
After: "Scope: /checkout at 390 px wide, logged out, Chrome 130, rendered DOM saved 2026-12-08. Flows: browse, add to cart, pay."
A score without a scope cannot be repeated.

## 2. Audit the rendered DOM, not the template
Before: a template with `{{ product.name }}` placeholders, read as the page.
After: the outerHTML saved after the scripts have run, with the real alt text, labels and roles in place.
Client-rendered content that is missing from the saved DOM is a finding about timing, not a pass.

## 3. Cite the criterion on every line
Before: "Images have no alt text."
After: "1.1.1 non-text content: img at line 12, src hero.png, no alt attribute. Fix: alt describes the message of the hero."
The criterion tells the owner which rule was broken and which test proves the fix.

## 4. Decide alt text by purpose
Before: `<img src="IMG_4412.jpg" alt="IMG_4412.jpg">`
After: `<img src="IMG_4412.jpg" alt="Customer holding a sealed parcel at the door">`, or `alt=""` for a decorative photo.
A file name as alt text is a WARN. A missing alt is a FAIL. Both are fixed by asking what the image is for.

## 5. A label is text tied to the field
Before: `<input type="email" placeholder="Email">` with no label. The placeholder vanishes on typing.
After: `<label for="email">Email address</label> <input id="email" type="email" autocomplete="email">`
Placeholder text does not count as a label, and its grey usually fails contrast.

## 6. Heading levels follow the outline
Before: `<h1>` followed by `<h4>` because the smaller size looked right.
After: `<h2>` with CSS for the size, and one `h1` per page.
The level is structure, and the size is style. Keep them apart.

## 7. Native elements first
Before: `<div onclick="addToCart()">Add to cart</div>`. No keyboard, no role, no name.
After: `<button type="button" onclick="addToCart()">Add to cart</button>`
The checker fails a div or span with onclick and no role. A role is a fallback, and a native button needs no extra work.

## 8. Focus must stay visible
Before: `button, a { outline: none; }` with no replacement, so keyboard users see nothing.
After: `:focus-visible { outline: 3px solid #1d4ed8; outline-offset: 2px; }`
Visible focus is part of keyboard access, and the manual walk confirms it on every control.

## 9. Contrast is a ratio, not a feeling
Before: "The grey helper text looks fine."
After: "`#777777` on `#ffffff` at 16 px is 4.48:1, needs 4.5:1, fails 1.4.3. `#767676` gives 4.54:1 and passes."
Give both colours and the ratio. Text at 24 px or more, or bold text at 18.66 px or more, needs 3:1.

## 10. Target size is 24 CSS pixels
Before: a 12 px close icon as the only control on a banner.
After: a 24 px control, or spacing that gives a 24 px circle around the icon. Inline links inside a sentence are exempt.
Check the rendered size in the browser, because stylesheet sizes are not in the saved markup.

## 11. Blink, marquee and autoplay are failures
Before: a `marquee` announcing a sale, which cannot be paused.
After: a static banner, or a list with a pause control. Autoplay video needs a control or no autoplay.
The checker fails blink and marquee and warns on autoplay media. Keep the WARN with a reason if a control exists elsewhere.

## 12. Reduced motion is a practice, not a pass
Before: a 300 ms slide on every card with no reduced-motion rule.
After: the rule in `references/contrast-and-motion.md`, with the transition set to none under `prefers-reduced-motion: reduce`.
2.3.3 is AAA. Report it as a practice item, so it is not mixed up with the AA pass or fail.

## 13. ARIA repairs the markup, it does not replace it
Before: `<span role="banner" onclick="save()">Save</span>`, a landmark role on a control.
After: `<button type="button" onclick="save()">Save</button>`
Use a role only when no native element fits. Never use `aria-hidden="true"` on something a user can focus, and make every `aria-labelledby` point to an id that exists.

## 14. Say what the checker cannot see
Before: "Contrast passes."
After: "Contrast passes for the 2 inline pairs. Stylesheet colours, the hover state and the focus ring were not resolved and are open manual items."
A manual item with its test is honest. A pass that was not measured is a false claim.

## 15. The manual set runs on the top three flows
Before: a checker score of 100 stated as "accessible".
After: keyboard walk through browse, add to cart and pay with visible focus confirmed; 200 percent zoom with no lost content; reduced motion checked; screen reader read of the headings list and landmarks list on each page.
A score measures the markup. The flows measure the product.

## 16. Errors are named in text and announced
Before: the email field turns red after a failed submit, with no message.
After: `<input id="email" aria-invalid="true" aria-describedby="email-err">` and `<p id="email-err" role="alert">Enter an email address such as name@example.com</p>`
Colour alone does not identify an error (3.3.1, A), and a status message must reach a screen reader (4.1.3, AA). The checker cannot see either, so the manual submit test covers them.

## 17. The language of each part is marked
Before: a Hindi phrase inside an English page, with no language change.
After: `<span lang="hi">...</span>` around the phrase, while the page keeps `lang="en"`.
The checker reads the page language only. Check changes of language (3.1.2, AA) in the manual pass, and list each one in the findings.

## When not to act
- The page needs a login the audit cannot use and no test account exists. Ask for one, and run the public pages only.
- The input is a screenshot or a design file with no markup. Use a design review, not the checker.
- The request is a legal certification or a statement of conformance. Write the audit, and say a legal or accessibility specialist must make any claim of conformance.
- The user wants fixes applied to the code now. Write the findings first, then ask which owner will apply them.

## What to return
- The findings path and the checker output with `Score: NN/100`.
- The count of FAIL, WARN and manual open items.
- Each WARN kept, with one sentence on why it stays.
- The manual items still open, with the test that closes each one.
- The final status line, exactly one of:
  - `Status: DONE`, when there is no FAIL, every WARN has a reason, and the manual set is complete
  - `Status: DONE_WITH_CONCERNS`, with each open manual item named
  - `Status: BLOCKED`, with the missing input named, such as the login or the rendered DOM

## References
- `references/wcag22-aa-map.md`: each success criterion, its level, what the checker covers, what a browser must test, and the manual test set.
- `references/contrast-and-motion.md`: the contrast formula, thresholds, worked ratios, placeholder rules, motion rules and a reduced-motion pattern.
- `references/fix-patterns.md`: before and after markup for every finding the checker raises, with the proof check for each.
- `scripts/check_a11y.py`: dependency-free checker for one HTML file. Samples are in `scripts/examples/`.
