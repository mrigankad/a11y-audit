#!/usr/bin/env python3
"""Audit one HTML file for WCAG 2.2 AA problems that show in the markup.

Usage:
    python check_a11y.py page.html

The file is parsed with html.parser. Each check prints one OK, WARN or FAIL line. The
line names the success criterion (SC) it maps to, the element with its line number,
and up to three instances. Contrast is computed for inline style colour and background
pairs only. Colours set in a stylesheet are not resolved, and the checker says so.
Checks that need a browser (focus order at run time, zoom, reflow, screen reader
output) are listed in references/wcag22-aa-map.md as manual tests.

Score: OK counts 1, WARN counts 0.5, FAIL counts 0, over all checks, times 100.
Exit code is always 0.
"""
import argparse
import re
from collections import Counter
from html.parser import HTMLParser

SKIP_INPUT_TYPES = {"hidden", "submit", "button", "reset", "image"}
CONTROL_TAGS = {"a", "button", "input", "select", "textarea"}
ROLES = set("""alert alertdialog application article banner button cell checkbox
columnheader combobox complementary contentinfo definition dialog directory document
feed figure form grid gridcell group heading img link list listbox listitem log main
marquee math menu menubar menuitem menuitemcheckbox menuitemradio meter navigation none
note option presentation progressbar radio radiogroup region row rowgroup rowheader
scrollbar search searchbox separator slider spinbutton status switch tab table tablist
tabpanel term textbox timer toolbar tooltip tree treegrid treeitem""".split())
NAMED = {"black": (0, 0, 0), "white": (255, 255, 255), "red": (255, 0, 0),
         "green": (0, 128, 0), "blue": (0, 0, 255), "gray": (128, 128, 128),
         "grey": (128, 128, 128), "silver": (192, 192, 192), "navy": (0, 0, 128),
         "yellow": (255, 255, 0)}
COLOR_RE = re.compile(r"#(?:[0-9a-f]{6}|[0-9a-f]{3})\b|rgba?\([^)]*\)|\b(?:%s)\b" % "|".join(NAMED), re.I)


def to_rgb(token):
    t = token.strip().lower()
    if t.startswith("#"):
        h = t[1:]
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    if t.startswith("rgb"):
        nums = re.findall(r"[\d.]+", t)
        if len(nums) >= 3:
            return tuple(min(255, int(float(n))) for n in nums[:3])
        return None
    return NAMED.get(t)


def luminance(rgb):
    def channel(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg, bg):
    hi, lo = sorted([luminance(fg), luminance(bg)], reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def parse_style(style):
    decls = {}
    for part in (style or "").split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            decls[k.strip().lower()] = v.strip()
    return decls


def px(value):
    m = re.fullmatch(r"([\d.]+)px", (value or "").strip().lower())
    return float(m.group(1)) if m else None


def needed_ratio(size_px, bold):
    size = size_px if size_px is not None else 16.0
    large = size >= 24 or (bold and size >= 18.66)
    return 3.0 if large else 4.5


class Audit(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang_present = False
        self.lang_value = ""
        self.title_seen = False
        self.title = ""
        self._in_title = False
        self._title_parts = []
        self._in_style = False
        self._style_parts = []
        self.mains = 0
        self.headings = []
        self._heading = None
        self.img_missing = []
        self.img_weak = []
        self.fields = []
        self.label_for = set()
        self._label_depth = 0
        self.ids = []
        self.labelledby = []
        self.tables_no_th = []
        self._tables = []
        self.positive_tab = []
        self.click_divs = []
        self.bad_roles = []
        self.hidden_focus = []
        self.controls_checked = 0
        self.controls_unnamed = []
        self._open = []
        self.target_small = []
        self.pairs = []
        self.motion_fail = []
        self.autoplay = []
        self.outline_inline = []
        self.animated = []

    @staticmethod
    def _desc(tag, attrs, line):
        keep = [f'{k}="{v}"' for k, v in attrs.items()
                if k in ("id", "src", "href", "type", "name", "role", "alt") and v]
        shown = " ".join(keep)[:60]
        return f"line {line} <{tag}{' ' + shown if shown else ''}>"

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        line = self.getpos()[0]
        desc = self._desc(tag, a, line)
        if tag == "html":
            self.lang_present = "lang" in a
            self.lang_value = a.get("lang", "").strip()
        if tag == "title":
            self.title_seen = True
            self._in_title = True
        if tag == "style":
            self._in_style = True
        if tag == "main" or a.get("role", "").strip().lower() == "main":
            self.mains += 1
        if re.fullmatch(r"h[1-6]", tag):
            self._heading = [int(tag[1]), [], line]
        if tag == "table":
            self._tables.append([line, False])
        if tag == "th" and self._tables:
            self._tables[-1][1] = True
        if tag == "label":
            self._label_depth += 1
            if "for" in a:
                self.label_for.add(a["for"])
        if tag == "img":
            alt = a.get("alt")
            if alt is None:
                self.img_missing.append(desc)
            elif alt.strip() and (re.search(r"\.(png|jpe?g|gif|svg|webp)\b", alt, re.I) or len(alt) > 150):
                self.img_weak.append(desc)
            if alt:
                for rec in self._open:
                    rec["parts"].append(alt)
        if tag in ("input", "select", "textarea"):
            kind = a.get("type", "text").lower() if tag == "input" else tag
            if not (tag == "input" and kind in SKIP_INPUT_TYPES):
                named = bool(a.get("aria-label", "").strip() or a.get("aria-labelledby")
                             or a.get("title", "").strip())
                self.fields.append({"desc": desc, "id": a.get("id", ""),
                                    "wrapped": self._label_depth > 0, "named": named, "line": line})
        if a.get("id"):
            self.ids.append(a["id"])
        if "aria-labelledby" in a:
            self.labelledby.append((desc, a["aria-labelledby"].split(), line))
        tabval = None
        if "tabindex" in a:
            try:
                tabval = int(a["tabindex"].strip())
            except ValueError:
                tabval = None
        if tabval is not None and tabval > 0:
            self.positive_tab.append(desc)
        role = a.get("role", "").strip().lower()
        if role and role.split()[0] not in ROLES:
            self.bad_roles.append(f'{desc} role="{role}"')
        if tag in ("div", "span", "li", "p", "td") and "onclick" in a and not role:
            self.click_divs.append(desc)
        native_focus = ((tag == "a" and "href" in a) or tag in ("button", "select", "textarea")
                        or (tag == "input" and a.get("type", "text").lower() != "hidden"))
        focusable = native_focus or (tabval is not None and tabval >= 0)
        if a.get("aria-hidden", "").lower() == "true" and focusable:
            self.hidden_focus.append(desc)
        if (tag == "a" and "href" in a) or tag == "button":
            self._open.append({"tag": tag, "desc": desc, "parts": [],
                               "attr": bool(a.get("aria-label", "").strip() or a.get("aria-labelledby")
                                            or a.get("title", "").strip())})
        elif self._open and a.get("aria-label", "").strip():
            for rec in self._open:
                rec["parts"].append(a["aria-label"])
        if tag in ("blink", "marquee"):
            self.motion_fail.append(desc)
        if tag in ("video", "audio") and "autoplay" in a:
            self.autoplay.append(desc)
        if a.get("style"):
            self._inline(tag, a, desc, line)

    def _inline(self, tag, a, desc, line):
        style = a["style"]
        d = parse_style(style)
        if re.search(r"outline\s*:\s*(none|0)\b", style, re.I):
            self.outline_inline.append(desc)
        if re.search(r"animation|transition", style, re.I):
            self.animated.append(line)
        if tag in CONTROL_TAGS or a.get("role") == "button":
            w, h = px(d.get("width")), px(d.get("height"))
            if (w is not None and w < 24) or (h is not None and h < 24):
                self.target_small.append(f"{desc} {w if w is not None else '?'}x{h if h is not None else '?'} px")
        fg_src = COLOR_RE.search(d.get("color", ""))
        bg_src = COLOR_RE.search(d.get("background-color", "") or d.get("background", ""))
        if fg_src and bg_src:
            fg, bg = to_rgb(fg_src.group(0)), to_rgb(bg_src.group(0))
            if fg and bg:
                weight = d.get("font-weight", "").lower()
                bold = weight == "bold" or (weight.isdigit() and int(weight) >= 700)
                size = px(d.get("font-size"))
                ratio = contrast(fg, bg)
                need = needed_ratio(size, bold)
                self.pairs.append((desc, fg_src.group(0), bg_src.group(0), ratio, need, size))

    def handle_endtag(self, tag):
        if tag == "title" and self._in_title:
            self._in_title = False
            self.title = "".join(self._title_parts).strip()
        if tag == "style":
            self._in_style = False
        if tag == "label":
            self._label_depth = max(0, self._label_depth - 1)
        if self._heading and tag == f"h{self._heading[0]}":
            level, parts, line = self._heading
            self.headings.append((level, "".join(parts).strip(), line))
            self._heading = None
        if tag == "table" and self._tables:
            line, has_th = self._tables.pop()
            if not has_th:
                self.tables_no_th.append(line)
        if tag in ("a", "button"):
            for i in range(len(self._open) - 1, -1, -1):
                if self._open[i]["tag"] == tag:
                    rec = self._open.pop(i)
                    name = "".join(rec["parts"]).strip()
                    self.controls_checked += 1
                    if not name and not rec["attr"]:
                        self.controls_unnamed.append(rec["desc"])
                    break

    def handle_data(self, data):
        if self._in_title:
            self._title_parts.append(data)
        if self._in_style:
            self._style_parts.append(data)
        if self._heading:
            self._heading[1].append(data)
        for rec in self._open:
            rec["parts"].append(data)

    def style_text(self):
        return "".join(self._style_parts).lower()


def tally(res, bad_status, label, issues, ok_text):
    if issues:
        more = f" and {len(issues) - 3} more" if len(issues) > 3 else ""
        res.append((bad_status, f"{label}: {len(issues)} found, e.g. " + "; ".join(issues[:3]) + more))
    else:
        res.append(("OK", f"{label}: {ok_text}"))


def results(au):
    res = []
    if not au.lang_present:
        res.append(("FAIL", "3.1.1 page language: html element has no lang attribute"))
    elif not au.lang_value:
        res.append(("FAIL", "3.1.1 page language: lang attribute is empty"))
    elif not re.fullmatch(r"[a-zA-Z]{2,3}(-[a-zA-Z0-9]{2,8})*", au.lang_value):
        res.append(("WARN", f"3.1.1 page language: lang=\"{au.lang_value}\" is not a BCP 47 tag"))
    else:
        res.append(("OK", f"3.1.1 page language: lang=\"{au.lang_value}\""))

    if not au.title_seen or not au.title:
        res.append(("FAIL", "2.4.2 page title: title element missing or empty"))
    else:
        res.append(("OK", f"2.4.2 page title: \"{au.title[:60]}\""))

    if au.mains == 0:
        res.append(("WARN", "1.3.1 landmarks: no main landmark, add one main element"))
    elif au.mains > 1:
        res.append(("WARN", f"1.3.1 landmarks: {au.mains} main landmarks, use one"))
    else:
        res.append(("OK", "1.3.1 landmarks: one main landmark"))

    h1s = [h for h in au.headings if h[0] == 1]
    if not au.headings:
        res.append(("WARN", "1.3.1 headings: none found, structure the page with h1 to h6"))
    elif len(h1s) != 1:
        res.append(("WARN", f"1.3.1 heading h1: {len(h1s)} found, a page needs exactly one"))
    else:
        res.append(("OK", "1.3.1 heading h1: one top heading"))
    skips, prev = [], 0
    for level, text, line in au.headings:
        if level > prev + 1:
            skips.append(f"line {line} h{prev} to h{level} ({text[:30]})")
        prev = level
    tally(res, "WARN", "1.3.1 heading order", skips, "no levels skipped")

    tally(res, "FAIL", "1.1.1 image alt", au.img_missing, "every img has an alt attribute")
    tally(res, "WARN", "1.1.1 image alt text", au.img_weak, "no file names or long alt text")

    ids = set(au.ids)
    unlabelled = [f["desc"] for f in au.fields
                  if not f["wrapped"] and not f["named"] and f["id"] not in au.label_for]
    tally(res, "FAIL", "1.3.1, 3.3.2 form labels", unlabelled,
          f"{len(au.fields)} fields, all labelled")
    tally(res, "FAIL", "4.1.2, 2.4.4 link and button names", au.controls_unnamed,
          f"{au.controls_checked} links and buttons, all named")
    tally(res, "WARN", "1.3.1 table headers", [f"line {n} table" for n in au.tables_no_th],
          "every table has a th")
    tally(res, "FAIL", "2.4.3 focus order", au.positive_tab, "no positive tabindex")
    tally(res, "FAIL", "2.1.1, 4.1.2 click handlers", au.click_divs,
          "no click handler on a div or span without a role")
    tally(res, "FAIL", "4.1.2 ARIA roles", au.bad_roles, "every role is a known ARIA role")
    tally(res, "FAIL", "4.1.2 aria-hidden", au.hidden_focus, "no focusable element is hidden")
    missing_refs = [f"{desc} points to missing id {r}" for desc, refs, _ in au.labelledby
                    for r in refs if r not in ids]
    tally(res, "FAIL", "4.1.2 aria-labelledby targets", missing_refs, "every reference resolves")
    dups = [f"id \"{k}\" x{v}" for k, v in Counter(au.ids).items() if v > 1]
    tally(res, "WARN", "1.3.1 unique ids", dups, "no duplicate ids")

    style = au.style_text()
    focus_issues = list(au.outline_inline)
    if re.search(r"outline\s*:\s*(none|0)\b", style) and ":focus-visible" not in style \
            and ":focus" not in style:
        focus_issues.append("stylesheet removes outline with no :focus or :focus-visible rule")
    tally(res, "WARN", "2.4.7 visible focus", focus_issues, "no outline removed without a replacement")

    tally(res, "WARN", "2.5.8 target size", au.target_small,
          "no inline control under 24 px (stylesheet sizes not resolved)")
    tally(res, "FAIL", "2.2.2 moving content", au.motion_fail, "no blink or marquee")
    tally(res, "WARN", "2.2.2, 1.4.2 autoplay media", au.autoplay, "no autoplay media")

    reduced = "prefers-reduced-motion" in style
    animated = bool(au.animated) or bool(re.search(r"animation|transition", style))
    if animated and not reduced:
        res.append(("WARN", "2.3.3 reduced motion (AAA, kept as practice): animation or transition "
                            "without a prefers-reduced-motion rule"))
    elif animated:
        res.append(("OK", "2.3.3 reduced motion: animation has a prefers-reduced-motion rule"))
    else:
        res.append(("OK", "2.3.3 reduced motion: no animation found"))

    if not au.pairs:
        res.append(("WARN", "1.4.3 contrast: no inline colour pairs, stylesheet colours not checked"))
    for desc, fg, bg, ratio, need, size in au.pairs:
        size_note = f"{size:g} px" if size is not None else "no px font size, 16 px assumed"
        text = f"1.4.3 contrast {desc}: {fg} on {bg} is {ratio:.2f}:1, needs {need:g}:1 ({size_note})"
        res.append(("OK" if ratio >= need else "FAIL", text))
    return res


def main():
    ap = argparse.ArgumentParser(description="Audit an HTML file for WCAG 2.2 AA problems visible in markup.")
    ap.add_argument("html", help="path to the HTML file")
    args = ap.parse_args()
    print(f"WCAG 2.2 AA markup audit: {args.html}")
    try:
        with open(args.html, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError as exc:
        print(f"[FAIL] cannot read {args.html}: {exc}")
        print("Score: 0/100")
        return 0
    au = Audit()
    au.feed(text)
    au.close()
    res = results(au)
    for status, msg in res:
        print(f"[{status:<4}] {msg}")
    ok = sum(1 for s, _ in res if s == "OK")
    warn = sum(1 for s, _ in res if s == "WARN")
    fail = sum(1 for s, _ in res if s == "FAIL")
    score = round(100 * (ok + 0.5 * warn) / len(res))
    print()
    print(f"OK {ok}  WARN {warn}  FAIL {fail}  of {len(res)} checks")
    print(f"Score: {score}/100")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
