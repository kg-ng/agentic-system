---
name: ui-design
description: Visual design rules for interfaces: layout, spacing and type scales, colour and contrast, design tokens, dark mode, and avoiding the generic template look. Use when building or reviewing any screen, component or style change.
---

# UI Design

## Overview

Good interface design is mostly constraint: a small set of spacing, type and colour values, applied the same way everywhere. Pick the scales first, put them in tokens, then build. Every check below can be run in the browser, so a reviewer does not need to trust taste.

## When to Use

- Building a new screen, component or theme
- Reviewing a UI change for visual consistency
- Fixing a page that "looks off" but nobody can say why
- Adding dark mode

## Process

### 1. Layout
- Pick one container max-width and one grid (for example 12 columns, 16px or 24px gutters). Do not mix widths per page.
- Group related things closer than unrelated things. Space between groups must be visibly larger than space inside a group.
- One primary action per view. Make it the most prominent control; secondary actions get weaker styling.
- Align to a few edges. Count the distinct left edges on a page; more than three or four usually means drift.
- Design the narrow viewport first, then add columns as width allows.

### 2. Spacing scale
Use a fixed scale, such as a 4px base: 4, 8, 12, 16, 24, 32, 48, 64. Nothing off the scale.

```css
:root {
  --space-1: 4px;  --space-2: 8px;  --space-3: 12px;
  --space-4: 16px; --space-6: 24px; --space-8: 32px; --space-12: 48px;
}
.card { padding: var(--space-4); gap: var(--space-3); }
```

### 3. Type scale
- Choose one ratio (1.2 or 1.25) and derive 5 to 7 sizes. Body is 16px or larger.
- Line height about 1.5 for body, 1.1 to 1.3 for headings. Line length 45 to 75 characters.
- At most two font families and three weights. Hierarchy comes from size and weight, not from colour alone.
- Use `rem` for type so user font-size settings still work.

### 4. Colour and contrast
- One brand colour, one neutral ramp (about 9 steps), and semantic colours for success, warning, error and info.
- Text contrast at least 4.5:1 (3:1 for large text and for UI borders and icons that carry meaning).
- Never signal state by colour alone; add an icon or text.
- Use colour sparingly: if everything is accented, nothing is.

### 5. Design tokens
Name tokens by role, not by value. Components read tokens only; no raw hex or pixel values in component code.

```css
:root {
  --color-bg: #ffffff;
  --color-surface: #f5f6f8;
  --color-text: #15171a;
  --color-text-muted: #4a5058;
  --color-accent: #2557d6;
  --color-danger: #b42318;
  --radius-1: 6px;
}
```

### 6. Dark mode
- Swap tokens, not components: redefine the same names under `[data-theme="dark"]` or `prefers-color-scheme`.
- Do not invert colours. Use a dark grey background (not pure black), lower the saturation of accents, and re-check contrast.
- Shadows lose effect on dark surfaces; express elevation with a lighter surface instead.
- Images and logos need a dark-safe variant or a neutral backing.

### 7. Avoiding the generic template look
- Do not default to a purple-blue gradient hero, three identical feature cards with icons, and a centred call to action.
- Use real content and real data in layouts; placeholder text hides spacing problems.
- Pick one distinctive decision (a typeface, a density, a colour) and apply it consistently, rather than many small effects.
- Cut decoration that carries no information: extra shadows, borders, gradients, emoji as icons.

## Browser checks for a reviewer
- Open DevTools, inspect computed `padding`, `margin` and `gap` on five elements; each value is on the scale.
- Inspect computed `font-size` on headings and body; each value is on the type scale.
- DevTools colour picker shows the contrast ratio; check text, muted text and disabled states.
- Search the stylesheet for raw colours: `grep -rE "#[0-9a-fA-F]{3,8}" src --include=*.css` should hit only the token file.
- Toggle dark mode and look for unreadable text, white boxes and invisible borders.
- Resize to 320px wide: no horizontal scroll, no overlapping text.
- Zoom the browser to 200%: layout still works.

## When NOT to use

- Wireframe or prototype stage where the goal is flow, not polish: use plain defaults.
- An established design system already exists: follow its tokens and components instead of making new scales.
- Internal throwaway tools where speed matters more than visual consistency.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "A few off-scale pixels won't matter" | Each exception teaches the next; the page drifts into inconsistency. |
| "Dark mode is just inverted colours" | Inversion breaks contrast, images and elevation. Design the tokens. |
| "It looks fine on my monitor" | Contrast and spacing fail on cheap screens and small viewports. Run the checks. |

## Red Flags

- Raw hex values or pixel sizes in component code
- More than two font families
- Body text under 16px or under 4.5:1 contrast
- Error or success shown only by colour
- Different gaps between identical card lists on different pages

## Verification

- [ ] Spacing, type and colour values all come from tokens
- [ ] Contrast checked for text, muted text and controls in both themes
- [ ] Checked at 320px wide and at 200% zoom
- [ ] One primary action per view
- [ ] Layout tested with real content, long strings included

## References

- WCAG 2.2 contrast: https://www.w3.org/TR/WCAG22/#contrast-minimum
- MDN, CSS custom properties: https://developer.mozilla.org/docs/Web/CSS/Using_CSS_custom_properties
- MDN, prefers-color-scheme: https://developer.mozilla.org/docs/Web/CSS/@media/prefers-color-scheme
- See also `accessibility-and-performance` in this repo.
