---
name: Goals
description: A private weekly planner designed as a considered, quiet, personal bulletin.
colors:
  paper: "oklch(98% 0.006 80)"
  paper-sunk: "oklch(96% 0.008 80)"
  ink: "oklch(22% 0.015 80)"
  ink-muted: "oklch(48% 0.012 80)"
  ink-faint: "oklch(72% 0.008 80)"
  rule: "oklch(88% 0.008 80)"
  rule-strong: "oklch(78% 0.01 80)"
  accent: "oklch(42% 0.12 25)"
  accent-faint: "oklch(42% 0.12 25 / 0.12)"
typography:
  display:
    fontFamily: "Fraunces, Source Serif 4, Georgia, serif"
    fontSize: "clamp(1.375rem, 1.1rem + 1.2vw, 1.875rem)"
    fontWeight: 400
    lineHeight: 1.3
    fontVariation: "\"opsz\" 48, \"wght\" 400"
  title:
    fontFamily: "Fraunces, Source Serif 4, Georgia, serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.45
    fontVariation: "\"opsz\" 24, \"wght\" 400"
  body:
    fontFamily: "Fraunces, Source Serif 4, Georgia, serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
    fontVariation: "\"opsz\" 18, \"wght\" 400"
  label:
    fontFamily: "Fraunces, Source Serif 4, Georgia, serif"
    fontSize: "0.75rem"
    fontWeight: 600
    letterSpacing: "0.14em"
    fontVariation: "\"opsz\" 14, \"wght\" 600"
    fontFeature: "\"smcp\" 1, \"c2sc\" 1"
  meta:
    fontFamily: "ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "0.8125rem"
    fontWeight: 500
    lineHeight: 1.6
spacing:
  xs: "0.5rem"
  sm: "0.75rem"
  md: "1.25rem"
  lg: "2rem"
  xl: "2.75rem"
  xxl: "4rem"
rounded:
  none: "0"
components:
  goal:
    typography: "{typography.title}"
    textColor: "{colors.ink}"
    backgroundColor: "transparent"
    rounded: "{rounded.none}"
    padding: "0.1rem 0"
  goal-done:
    typography: "{typography.body}"
    textColor: "{colors.ink-faint}"
    backgroundColor: "transparent"
    rounded: "{rounded.none}"
    padding: "0.1rem 0"
  goal-week:
    typography: "{typography.display}"
    textColor: "{colors.ink}"
    backgroundColor: "transparent"
    rounded: "{rounded.none}"
  mark-done:
    typography: "{typography.label}"
    textColor: "{colors.ink-faint}"
    backgroundColor: "transparent"
    rounded: "{rounded.none}"
  mark-done-hover:
    textColor: "{colors.accent}"
  add-goal:
    typography: "{typography.label}"
    textColor: "{colors.ink-faint}"
    backgroundColor: "transparent"
    rounded: "{rounded.none}"
    padding: "0.35rem 0"
  context-link:
    typography: "{typography.label}"
    textColor: "{colors.ink-muted}"
    backgroundColor: "transparent"
    rounded: "{rounded.none}"
    padding: "0 0 2px 0"
  context-link-active:
    textColor: "{colors.ink}"
  ledger:
    typography: "{typography.body}"
    textColor: "{colors.ink-muted}"
    backgroundColor: "{colors.paper-sunk}"
    rounded: "{rounded.none}"
    padding: "{spacing.md} {spacing.lg}"
  ledger-target:
    backgroundColor: "{colors.accent-faint}"
---

# Design System: Goals

## 1. Overview

**Creative North Star: "The Weekly Bulletin"**

Goals is a private weekly planner that reads like a printed bulletin — a page someone composes for themselves each Monday, glances at through the week, and closes without ceremony. The visual system is built around a single conviction: *typography carries the interface*. There are no cards, no shadows, no colored buttons, no chrome. Hierarchy arrives through scale, weight, and hairline rules — the same way it arrives in a well-set magazine spread or a thoughtful lab notebook.

The system is specifically designed as the anti-SaaS. Generic productivity apps — blue accents on white cards, slate neutrals, rounded CTAs, shadow boxes, streaks, celebrations — are explicitly forbidden. The surface is warm paper, the body is deep warm ink, and the one accent is an oxblood red held in reserve for moments of gentle emphasis (the active context, the archive label). Completion is quiet: done goals recede into a ledger in muted ink, they do not celebrate. Empty states are matter-of-fact. There is no "welcome back" copy, no encouragement, no mascot, no exclamation mark.

The palette is OKLCH-canonical. Every neutral is tinted toward the warm brand hue (chroma 0.005–0.015 at 80° hue) so the page never shows a pure white or pure black — both feel harsh under daylight and wrong for the editorial register.

**Key Characteristics:**
- Warm paper + deep warm ink + one oxblood accent (≤10% of any surface)
- Fraunces variable serif end-to-end on the app; the `/pr` essay page keeps its own mono voice
- Hairline 1px rules as structure; zero shadows, zero rounded boxes
- Small-caps labels (via OpenType `smcp` + `c2sc`) for meta, never `text-transform: uppercase` with letter-spacing hacks
- Varied vertical spacing for rhythm — same padding everywhere is banned
- Completion recedes rather than celebrates

## 2. Colors

A restrained, warm-neutral palette with one oxblood accent. Every surface leans yellow-warm (hue 80°); the accent leans wine-warm (hue 25°). No blues anywhere, ever.

### Primary
- **Oxblood Ink** (`oklch(42% 0.12 25)`): the single accent. Used for the active-context underline, the "archive · week N" label on read-only weeks, the focus border on the mark-done button, and the drag-target background tint on the completed ledger. Never on buttons, never on icons, never on decorative elements. The rarity is the point.
- **Oxblood Ink, Faint** (`oklch(42% 0.12 25 / 0.12)`): the translucent tint used on the completed-ledger surface when a week goal is being dragged into it. Applied only during drop-target state; never static.

### Neutral
- **Paper** (`oklch(98% 0.006 80)`): the page surface. A warm off-white with a whisper of yellow. Never replace with `#fff`.
- **Paper, Sunk** (`oklch(96% 0.008 80)`): the slightly darker paper used for the completed-ledger strip at the bottom of the page. A tonal layer, not a card.
- **Deep Warm Ink** (`oklch(22% 0.015 80)`): body text, week goals, day goals. Never replace with `#000` or pure gray.
- **Ink, Muted** (`oklch(48% 0.012 80)`): metadata — the long date in the dateline, day headers, section labels, ledger items.
- **Ink, Faint** (`oklch(72% 0.008 80)`): completed / done goal text; the recessive state.
- **Rule** (`oklch(88% 0.008 80)`): hairline dividers — under day headers, between zones, under the page header, at the top of the week-nav footer.
- **Rule, Strong** (`oklch(78% 0.01 80)`): slightly darker hairline, used for the dashed border of the `add` placeholder when the user is being invited to act.

### Named Rules

**The No-Blue Rule.** Blue is the signature color of the anti-references this system rejects (generic SaaS, corporate productivity, dark IDE chic). Blue is forbidden. If an interaction needs attention, it earns the oxblood accent; if not, it stays ink.

**The Ten-Percent Rule.** The oxblood accent covers ≤10% of any rendered screen. It is structurally scarce. Violating this makes the page feel like a marketing landing, not a bulletin.

**The No-Pure Rule.** No `#000`, no `#fff`, no untinted grays. Every neutral is offset toward the warm hue (chroma ≥ 0.005 at hue 80°). Pure values read cold and wrong on this paper.

## 3. Typography

**Display Font:** Fraunces (variable — `opsz` 9–144, `wght` 300–700), self-hostable, full Latin + Cyrillic.
**Body Font:** Fraunces (same family — the opsz axis is the voice shift, not a family swap).
**Label Font:** Fraunces at `opsz 14, wght 600` with OpenType `smcp` + `c2sc` features for real small caps.

**Character:** A single variable serif carries the entire application. The optical-size axis (`opsz`) delivers genuinely different typographic cuts for display (large, dense, confident) versus body (small, open, patient) from the same file — the kind of optical tuning metal-type designers did by hand a century ago. Using a single family is the editorial commitment; pairing it with a sans would soften the conviction.

The public `/pr` essay page is a deliberate exception: it keeps a `ui-monospace` voice because it is a long-form essay *about* the product, not *in* the product. The paper/ink/accent tokens are shared.

### Hierarchy

- **Display** (weight 400, `clamp(1.375rem, 1.1rem + 1.2vw, 1.875rem)`, line-height 1.3): the week goal. Set with `"opsz" 48` for open, generous forms. One line, max 40em.
- **Title** (weight 400, 1.0625rem, line-height 1.45): every day goal. Set with `"opsz" 24` — the sweet spot where the letter drawing is still confident but the counters open for small-size reading.
- **Body** (weight 400, 1rem, line-height 1.5): default body. Set with `"opsz" 18`. Used for the ledger item text.
- **Label** (weight 600, 0.75rem, letter-spacing 0.14em, `smcp` + `c2sc`): day headers (`mon`, `tue`…), section labels (`week goal`, `completed`), the dateline (`week 17 · 20 apr 2026`), the context toggle (`work`, `personal`), the `mark done` keyboard button, the `add` placeholders. All small-caps via OpenType features.
- **Meta** (mono, weight 500, 0.8125rem): used only on the `/pr` essay page. The main app does not mix mono.

### Named Rules

**The One-Family Rule.** The app is set entirely in Fraunces. Mixing a second family would break the editorial commitment. The essay page at `/pr` is the single exception, and its mono voice is a deliberate *contrast* — not a fallback.

**The Real Small-Caps Rule.** Labels use OpenType `smcp` + `c2sc`. Never `text-transform: uppercase` with `letter-spacing: 0.2em` — that's a fake small-caps ransom-note look, and it is forbidden. If the label's text is Cyrillic and the font lacks Cyrillic smcp glyphs, the fallback is leaving the label as-written in lowercase, *not* reaching for text-transform tricks.

**The No-Gradient-Text Rule.** Type is set in a single solid color. Gradient text (`background-clip: text`) is forbidden. Emphasis comes from weight and size, not from decorative color shifts.

## 4. Elevation

The system is completely flat. There are no shadows, anywhere, ever. Depth is conveyed through:

1. **Tonal layering.** The completed ledger sits on `paper-sunk` — a 2% darker paper — to read as lower than the surrounding page without any shadow.
2. **Hairline rules.** Sections separate with a single 1px line in `--rule`. Major transitions (between the week goal and the day strip, before the week-nav footer) use slightly more vertical space around the rule; minor transitions (under a day header) use less.
3. **Varied vertical spacing.** Zones breathe at different rates — the week goal zone is airy (`2.75rem` top margin), the day strip is denser (`1.25rem` inter-column gap), the completed ledger is airy again. The rhythm is the hierarchy.

### Named Rules

**The No-Shadow Rule.** `box-shadow` is forbidden on all content elements. The only legitimate near-shadow is a 1px `box-shadow` acting as a writing underline on focused editable text (`box-shadow: 0 1px 0 0 var(--ink-muted)`), which is not depth but a hairline in disguise.

**The Flat-By-Default Rule.** Surfaces are flat. When a drag-drop state requires visual response, the target's hairline *thickens* (1px → 2px) or *colors* (neutral → oxblood) — never elevates.

## 5. Components

### Goals (signature component)

A goal is not a card. It is a line of serif type set on paper, with no container, no border, no shadow. The hit target is the element itself; affordances arrive on hover or focus.

- **Default:** Fraunces at `opsz 24`, weight 400, size 1.0625rem, color `--ink`. Cursor is `grab` when the goal is draggable (live weeks); cursor is `text` when focused for inline edit.
- **Editing (contenteditable focus):** a 1px hairline appears *under* the text via `box-shadow: 0 1px 0 0 var(--ink-muted)` — a writing line, not a form field. The cursor is a text caret. Enter commits; Escape reverts.
- **Done:** color shifts to `--ink-faint`, size drops one step (0.9375rem), `opsz` drops to 18. The goal recedes into the ledger visually — still a record, no longer competing.
- **Readonly (archive week):** color `--ink-muted`, cursor `default`, no edit affordance, no mark-done button, not draggable.
- **Dragging:** `opacity 0.55`, `transform: translateY(-1px) rotate(-0.5deg)`. A paper-lifted feel, no shadow. Respects `prefers-reduced-motion` — the transform is disabled there.
- **Mark-done button** (appears on hover or focus, keyboard-accessible): a small-caps `mark done` text button, color `--ink-faint`, no background, no border until focused. On focus it gains an oxblood border-bottom. This is the keyboard alternative to drag-to-done and is required for a11y.

### Week Goal

Same component as Goal, with the `--week` modifier. Uses Display typography (`opsz 48`) instead of Title. Sits at the top of the page, max 40em wide, left-aligned, a single confident line.

### Add Affordance

A text button, not a box. Small-caps `add` (day) or italic serif `add the week's goal` (week). Bottom border is a 1px dashed line in `--rule-strong`; on hover it becomes solid and ink-muted. No fill, no rounded corners, no explicit affordance chrome.

### Context Toggle

Two plain text links (`work`, `personal`), small-caps, spaced by `--space-md`. The active link has an oxblood underline 1px below the baseline; the inactive link has no underline and `--ink-muted` color. Transitions on color and border-color only (180ms, ease-out-quart). No pills, no background colors, no circle-dots.

### Dateline

`week 17 · 20 apr 2026` set in small-caps at the top of the page, with a 1px hairline rule beneath separating the dateline from the week goal. On archive weeks the prefix `archive · ` is added in the oxblood accent — the one place where the accent signals state.

### Hairline Rule

A 1px horizontal line in `--rule`. Used between zones. Never combined with padding stripes, never "decorated" into a divider with text-in-the-middle. It is the most emphatic element in the system precisely because it is the most minimal.

### Ledger (completed zone)

The only surface with a background color — `paper-sunk`, a 2% darker paper. No border, no shadow. When dragging a goal over it, the background tints to `accent-faint` (translucent oxblood) and reverts on leave. Contains the small-caps label `completed` and the completed week goal as a `ledger__item`.

### Week Nav

Two text links at the page footer — `← previous` and `next →`, lowercase, small-caps, `--ink-muted` color. Disabled direction uses `visibility: hidden` — the space is reserved so the active link stays in place. Separated from content by a hairline rule above.

## 6. Do's and Don'ts

### Do:
- **Do** set every neutral in OKLCH with chroma ≥ 0.005 at hue 80°. Warm-tinted neutrals, always.
- **Do** use Fraunces `opsz` to vary voice between display and body. The axis is the tool.
- **Do** reach for real OpenType small caps (`font-feature-settings: "smcp" 1, "c2sc" 1`) for all labels.
- **Do** use hairline 1px rules as the primary structural device. Thicker borders require justification.
- **Do** keep the oxblood accent to ≤10% of any screen — active context, archive label, drag-target tint, focus state on the mark-done button. Nothing else.
- **Do** vary vertical spacing between zones. The rhythm carries the hierarchy.
- **Do** make completion quiet — done goals recede to `--ink-faint` and shrink one size step.
- **Do** respect `prefers-reduced-motion` by disabling the drag lift transform and collapsing all state transitions to near-instant.

### Don't:
- **Don't** use blue. Anywhere. Ever. Blue is the signature of the anti-references this system rejects (generic SaaS dashboards, corporate productivity tools like Asana/Monday/ClickUp, dark IDE aesthetics). Quoting PRODUCT.md directly: *"Generic SaaS dashboards — blue accent on white cards, slate neutrals, shadow boxes, Inter everywhere. The current state of this app is the anti-reference."*
- **Don't** ship cards. No `border-radius`, no `box-shadow`, no rounded containers around goals. A goal is a line of type, not a pill.
- **Don't** use `#000` or `#fff` or pure gray. Every color has warm chroma.
- **Don't** use `text-transform: uppercase` + `letter-spacing` to fake small caps. OpenType `smcp` or lowercase text — nothing in between.
- **Don't** animate `box-shadow`, `width`, `height`, or any layout property. Transforms and opacity only.
- **Don't** add gradient text (`background-clip: text` with a gradient). Single solid colors, always.
- **Don't** use the oxblood accent to mark completion — completion is quiet, it recedes, it does not celebrate. The accent is reserved for active/archive signaling.
- **Don't** add streaks, confetti, XP, mascots, progress rings, cartoon illustrations, "Great job!" copy, exclamation marks, or emoji. PRODUCT.md forbids the habit-tracker aesthetic explicitly.
- **Don't** add empty-state illustrations or onboarding copy. This is a single-user app; the user already knows what it is.
- **Don't** introduce sidebars, top nav bars, logos, breadcrumbs, or any app-shell chrome. The page is a single-column composition that reads top-to-bottom, not an application shell.
- **Don't** use a second font family in the main app. Fraunces only. The `/pr` essay page's monospace voice is a deliberate exception, not a precedent.
