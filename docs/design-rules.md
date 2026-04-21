# Design Rules

Target aesthetic: **Linear**. Calm, dense, monochrome with one accent, sharp
typography, near-zero chrome. Read this before building any UI; reference it in
every prompt you hand Claude Code.

## 1. Core principles

1. **Information first.** Chrome never competes with content. No decorative
   borders, no drop shadows on cards, no gradients, no glass.
2. **Density is respect.** Users run dozens of deals per week; every unneeded
   pixel of padding costs them scrolls. Default to compact spacing; provide a
   toggle for comfortable.
3. **One accent.** Everything else is grayscale. Color earns its way in only to
   signal: stage pills, status chips, destructive actions.
4. **Keyboard-first.** Every primary action has a shortcut. The mouse is a
   fallback, not the default.
5. **No loading spinners over content.** Use skeletons sized to the content
   that's coming. Spinners only for actions (button loading states).
6. **Empty states are a screen, not a fallback.** They explain what the screen
   does and offer the next action.

## 2. Color

### Base palette (grayscale)

```
--color-bg              #0A0A0A   /* dark mode page bg */
--color-bg-elevated     #141414
--color-bg-hover        #1C1C1C
--color-surface         #191919
--color-border          #262626
--color-border-strong   #333333
--color-text            #E6E6E6
--color-text-muted      #9CA3AF
--color-text-subtle     #6B7280
--color-text-disabled   #4B5563

/* Light mode */
--color-bg-light            #FFFFFF
--color-bg-elevated-light   #FAFAFA
--color-bg-hover-light      #F4F4F5
--color-surface-light       #FFFFFF
--color-border-light        #E4E4E7
--color-border-strong-light #D4D4D8
--color-text-light          #18181B
--color-text-muted-light    #52525B
--color-text-subtle-light   #71717A
```

### Accent

```
--color-accent         #5E6AD2   /* Linear-ish violet. Default. */
--color-accent-hover   #6E7AE2
--color-accent-active  #4E5AC2
--color-accent-muted   #5E6AD21A   /* 10% alpha for backgrounds */
```

Alternative: `#2563EB` (restrained blue) if the violet reads too loud against
the firm's brand. Pick one and lock it.

### Semantic colors

Use sparingly — only on pills, badges, and toasts. Never on large surfaces.

```
--color-success  #16A34A
--color-warning  #D97706
--color-danger   #DC2626
--color-info     #0EA5E9
```

### Stage colors (pills)

```
sourced          neutral / gray
first_contact    blue
first_call       blue
nda              indigo
im_received      indigo
initial_review   violet
management_call  violet
site_visit       violet
deep_diligence   amber
ic_review        amber
term_sheet       orange
legal            orange
closed           green
passed           gray (muted)
lost             red (muted)
on_hold          yellow (muted)
```

All pill backgrounds are the color at 12% alpha; text is the same color at full
saturation. No solid fills.

## 3. Typography

- **Font**: Inter (Inter Tight, actually — slightly tighter). Fallback: Geist.
  Load variable.
- **Weights**: 400 body, 500 labels + table headers, 600 headings.
- **Never** use 700. If it reads as "not heavy enough," size it up instead.

### Scale

```
--text-xs   11px / 16px line-height   /* pills, table meta */
--text-sm   13px / 18px               /* table body, buttons */
--text-base 14px / 20px               /* forms, body */
--text-md   16px / 24px               /* subheads */
--text-lg   18px / 26px               /* section headers */
--text-xl   22px / 28px               /* page titles */
--text-2xl  28px / 34px               /* display, sparingly */
```

Tabular numerals everywhere a number appears in a column: `font-variant-numeric:
tabular-nums`.

## 4. Spacing

4 px base unit. Use the following ramp only:

```
--space-0   0
--space-1   4px
--space-2   8px
--space-3   12px
--space-4   16px
--space-5   20px
--space-6   24px
--space-8   32px
--space-10  40px
--space-12  48px
--space-16  64px
```

Never invent new values. If something doesn't fit, the layout is wrong.

### Density defaults

- Table row height: **32 px** compact / **40 px** comfortable.
- Table cell horizontal padding: **12 px** (both modes).
- Form field height: **32 px**.
- Button height: **28 px** (small) / **32 px** (default) / **36 px** (large).
- Slide-over width: **640 px**. Never full-bleed.
- Modal width: **480 px** default / **640 px** for complex forms.
- Sidebar: **240 px** expanded / **56 px** collapsed.

## 5. Borders & radii

- Borders: **1 px solid** using `--color-border` (dividers) or
  `--color-border-strong` (controls at rest).
- Radii:
  ```
  --radius-sm  4px    /* pills, chips, inputs */
  --radius-md  6px    /* buttons, cards, slide-over */
  --radius-lg  8px    /* modals */
  --radius-xl  12px   /* dashboard tiles only */
  ```

No `border-radius: 9999px` except for avatars.

## 6. Shadows

Avoid. Use border + elevation-colored background instead.

Exceptions:

- Slide-over: `0 0 0 1px var(--color-border), -8px 0 24px rgba(0,0,0,0.12)`.
- Modal backdrop: semi-transparent `rgba(0,0,0,0.4)`.
- Popovers / menus: `0 0 0 1px var(--color-border), 0 4px 12px rgba(0,0,0,0.08)`.

Never use blurred drop shadows on cards, buttons, or the sidebar.

## 7. Motion

- **Duration**: 120 ms for micro (hover), 180 ms for state changes, 240 ms for
  panel slides. Never exceed 280 ms.
- **Easing**: `cubic-bezier(0.16, 1, 0.3, 1)` — Linear's signature spring-ish
  ease-out. Use this for all panel slides and expansions.
- **Hover states**: background change only. Never scale. Never translate.
- **Focus states**: 2 px accent ring, 2 px offset. Never remove outlines.
- **Avoid**: any "delightful" bounce, wiggle, or pop. No animated illustrations.

## 8. Components

### 8.1 Button

```
Primary   bg accent,    text white,    no border
Secondary bg surface,   text default,  1px border-strong
Ghost     bg transparent, text default, no border, hover adds bg-hover
Danger    bg danger,    text white,    no border
```

Disabled = 40% opacity, `cursor: not-allowed`.

Sizes: 28 / 32 / 36 px height. Default to 32.

Icons: 16 px in 28/32, 18 px in 36. Always leading; 8 px gap.

### 8.2 Pill / badge

- Height 20 px, horizontal padding 8 px, `--text-xs`, weight 500.
- Background: color at 12% alpha. Text: color at full.
- Never a solid fill, never a border.

### 8.3 Input / select / textarea

- Height 32 px (input, select). Textarea `min-height: 80 px`.
- 1 px border, 4 px radius, 12 px horizontal padding.
- Focus: accent ring, no border color change.
- Error: border color = danger, helper text below in danger.

### 8.4 Table

- Header row: `--color-bg-elevated`, sticky on scroll. 11 px text, weight 500,
  uppercase-off, letter-spacing normal.
- Body rows: 32 px tall compact / 40 px comfortable. `--text-sm`.
- Hover: row bg = `--color-bg-hover`. Selected row: left border 2 px accent,
  bg = accent at 6% alpha.
- Column dividers: none. Row dividers: 1 px `--color-border`.
- Sortable header: chevron appears on hover and when sorted; click to cycle
  asc → desc → unsorted.
- Right-align numeric columns. Tabular numerals.
- Column resize: grip on hover at the right edge, 4 px target.

### 8.5 Slide-over

- Slides from right, 640 px wide, 240 ms.
- Dimmer overlay under it, `rgba(0,0,0,0.4)`.
- Close: `Esc`, click-outside, or `X` in top-right.
- Tabs pinned at top below the header. Scroll the content below.

### 8.6 Modal

- Centered, 480 / 640 px. Same ease, same duration.
- Primary action right-aligned in footer; Cancel to its left as Ghost.

### 8.7 Toast

- Bottom-right, stack upwards.
- Width 360 px. Height auto. Border + bg-elevated, no shadow.
- Auto-dismiss 4 s (success) / persistent (error, with dismiss button).
- Icon leading, 16 px, colored semantic.

### 8.8 Command palette (`⌘K`)

- Centered, top 20% of viewport. 640 px wide.
- Search input at top, 36 px.
- Result groups with subtle headers (11 px, muted).
- Arrow keys navigate; Enter activates; Esc closes.

### 8.9 Empty state

- Centered in the container, max-width 360 px.
- 16 px icon (line, not filled), `--text-md` heading, `--text-sm` description,
  primary action button.

## 9. Layout

- Top bar: 48 px tall, `--color-bg-elevated`, 1 px bottom border. Holds page
  title left, contextual actions right.
- Sidebar: as above. No bottom border; full-height left border at 1 px.
- Content area: 24 px padding by default; the pipeline grid runs edge-to-edge.
- Max content width: none on tables; 960 px on prose/settings views.

## 10. Iconography

- Lucide icons, 1.5 px stroke, size 14 / 16 / 18 / 20.
- Never mix icon libraries.
- No filled icons except in small pill contexts where a filled dot signifies
  state.

## 11. Accessibility

- WCAG AA contrast minimum. Verify text-on-bg pairings for both themes.
- Every control has a focus state. Never `outline: none`.
- Every icon-only button has an `aria-label`.
- Modal / slide-over trap focus; Esc closes; focus returns to trigger.
- Table rows are `role="row"`; header cells `role="columnheader"` + `aria-sort`.
- Respect `prefers-reduced-motion`: drop to 0 ms durations except `opacity`.

## 12. Review checklist

Before shipping any screen:

- [ ] Works in compact + comfortable density.
- [ ] Works in light + dark.
- [ ] All interactive elements reachable by keyboard.
- [ ] Focus order matches visual order.
- [ ] No off-ramp colors (only the accent + grays + semantic).
- [ ] No custom spacing values (only the ramp).
- [ ] All icons from Lucide, consistent weight.
- [ ] Empty state exists and explains the screen.
- [ ] Loading uses skeletons, not spinners over content.
- [ ] Under 280 ms for every transition.
