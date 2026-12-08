# Contrast and motion

## The contrast formula
The checker uses the WCAG 2.x relative luminance formula. Each sRGB channel `c` (0 to 255) is first scaled to 0 to 1:

- If `c <= 0.03928`, linear value = `c / 12.92`.
- Otherwise, linear value = `((c + 0.055) / 1.055) ^ 2.4`.

Luminance `L = 0.2126 R + 0.7152 G + 0.0722 B` on the linear values. For two colours, with the lighter as `L1` and the darker as `L2`:

`contrast = (L1 + 0.05) / (L2 + 0.05)`

The result is a ratio from 1:1 to 21:1. Alpha is ignored by the checker, so a semi-transparent colour must be flattened to its final colour before it is tested.

## Thresholds
| Text | Minimum for AA (1.4.3) | Minimum for AAA (1.4.6) |
|---|---|---|
| Normal text | 4.5:1 | 7:1 |
| Large text: 24 px or more, or 18.66 px bold or more | 3:1 | 4.5:1 |
| Non-text parts of UI and graphics (1.4.11) | 3:1 | not defined |

The checker reads `font-size` in px and `font-weight` from the inline style. If the size is in em or rem, it assumes 16 px and says so in the output. Recheck those cases by hand with the rendered size.

## Worked numbers
These values were computed with the formula above.

| Foreground on background | Ratio | Normal text | Large text |
|---|---|---|---|
| `#777777` on `#ffffff` | 4.48:1 | Fails (needs 4.5) | Passes |
| `#767676` on `#ffffff` | 4.54:1 | Passes | Passes |
| `#595959` on `#ffffff` | 7.00:1 | Passes AA and AAA | Passes |
| `#1d4ed8` on `#ffffff` | 6.70:1 | Passes AA | Passes |
| `#ffffff` on `#f2f2f2` | 1.12:1 | Fails | Fails |

The `#777777` case is the common trap. It looks grey enough to pass and does not. Moving to `#767676` is the smallest change that passes on white.

## Placeholder and disabled text
- Placeholder text is still text. It needs 4.5:1 against its field. Many default placeholder greys fail.
- Disabled controls are exempt from 1.4.3 only when they are truly inactive. Their label should still be readable enough for a user to know what the control is.

## Motion rules
- 2.2.2 (A): content that moves, blinks or scrolls for more than five seconds must have a pause, stop or hide control. `blink` and `marquee` fail the check outright, because they cannot be controlled. Autoplay media is a WARN, because a control may exist elsewhere on the page.
- 2.3.3 (AAA): animation from interaction can be disabled. The checker reports a missing `prefers-reduced-motion` rule as a WARN and labels it as a practice, because the criterion itself is AAA.

## A reduced-motion pattern
```css
.card { transition: box-shadow 200ms ease; }

@media (prefers-reduced-motion: reduce) {
  .card { transition: none; }
}
```
Keep the reduction to the motion itself. Do not remove the state change, so a hover still shows, and do not use a fade in place of a slide without checking the new effect for motion as well.

## Focus rings
- A focus ring is a visible outline, or a clearly different border or background, at 3:1 against the surrounding colours (1.4.11).
- `outline: none` with no replacement fails 2.4.7. The checker reports this as a WARN, both when the inline style removes the outline and when a stylesheet does so without a `:focus` or `:focus-visible` rule.
- A suitable pattern: `:focus-visible { outline: 3px solid #1d4ed8; outline-offset: 2px; }`.
