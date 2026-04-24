# Design Brief — Goals, Editorial Redesign

Produced by `/impeccable shape`. Not code — a planning artifact. Implementation follows approval.

## 1. Feature Summary

Redesign the Goals app from generic SaaS ("slate + blue + shadow cards") into a considered, quiet, personal weekly bulletin. Three surfaces in scope: the live week view, the archived-week read-only state, and the `/pr` launch post. One coherent editorial system across all three, serving one user.

## 2. Primary User Action

**Read the week at a glance in the morning, and drag one thing to done without ceremony.** Everything else — editing, navigating weeks, switching Work/Personal — is secondary and should not compete with the reading rhythm.

## 3. Design Direction

### Color strategy: Restrained

Tinted paper-white surface, deep warm ink for type, one small accent reserved for the active week marker and the active context tab. No blue. No shadows as hierarchy. The accent is oxblood/aged-red — editorial, warm, never used for "done" (per PRODUCT.md principle 5: *done is quiet*, so the accent does not celebrate completion).

Tokens (proposed, to be locked in DESIGN.md during build):

- `--paper` — `oklch(98% 0.006 80)` — warm off-white, slight yellow bias
- `--ink` — `oklch(22% 0.015 80)` — deep warm black, never `#000`
- `--ink-muted` — `oklch(48% 0.012 80)` — for metadata, section labels
- `--ink-faint` — `oklch(72% 0.008 80)` — for completed/archived goal text
- `--rule` — `oklch(88% 0.008 80)` — thin horizontal rules, borders
- `--accent` — `oklch(42% 0.12 25)` — aged red / oxblood, used sparingly
- `--paper-sunk` — `oklch(96% 0.008 80)` — for the "done" zones (a darker shade of paper, not a colored box)

### Theme scene sentence

> "Oleksandr at 08:45 on a Tuesday, daylight on the desk, coffee cooling, scanning the week before the first call — the page should feel like a printed planner opened flat, not an app booting up."

Light. No dark mode for the main app in v1 — the scene is specifically a morning desk. Dark mode can return later if an evening scene earns it. The `/pr` page keeps its existing `prefers-color-scheme: dark` support since it's a public essay page viewed from anywhere.

### Typography

**Single family: Fraunces (variable, opsz + wght axes).** Full Cyrillic coverage, free via Google Fonts (or self-hosted WOFF2 in `/static/fonts/`). One family end-to-end on the main app gives unmistakable editorial voice without the brittleness of a display+body pairing. Opsz axis means small goal-text and large week headers use genuinely different optical cuts of the same design.

- Display (week number, archive date): Fraunces opsz=144, wght=400, small caps where it earns it
- Section labels ("Work" / "Personal" / "Mon"–"Fri" / "Week 17"): Fraunces opsz=14, wght=600, tracking +0.08em, uppercase
- Goal text (the content that matters): Fraunces opsz=24, wght=400, size ~1.0625rem, line-height 1.5
- Meta (dates, week-start): Fraunces opsz=12, wght=500, size 0.8125rem

The `/pr` page keeps its existing `ui-monospace` voice — it's already strong and coherent as a launch essay, and the mono/serif contrast between the essay and the app is a feature (the essay *describes* the app; they don't need to be visually identical). Both pages share the paper/ink/accent tokens.

### Anchor references

- **The Morning Briefing email (NYT)** — sectioned weekly rhythm, generous leading, restrained dateline.
- **The Browser (thebrowser.com) daily email** — a considered list read in the morning, one person's voice, mono/serif marriage.
- **iA Writer / iA Presenter** — typography IS the product, no chrome, warm-light aesthetic.
- **Edward Tufte printed pages (Visual Display, Envisioning Information)** — thin rules as structure, small-caps labels, ink economy.

Anti-references stay locked in PRODUCT.md. The category-reflex check: this must not look like "productivity-app training data" — no streaks, no blue CTAs, no card grids.

## 4. Scope

- **Fidelity:** production-ready. Not a sketch.
- **Breadth:** three surfaces — live index, archived week state (same template, `is_current=False`), `/pr` launch post.
- **Interactivity:** shipped quality. All existing interactions preserved: drag-to-done, click-to-edit, keyboard alternatives per PRODUCT.md accessibility requirements.
- **Time intent:** polish until it ships. Single PR, then iterate with `/impeccable polish` and `/impeccable critique` once live.

## 5. Layout Strategy

**The page reads top-to-bottom like a printed page, not left-to-right like an app shell.** No sidebar. No top nav bar. No logo.

Vertical rhythm (mobile and desktop, same order — this is a single-column composition that gains width, not structure, at wider viewports):

1. **Dateline.** Small-caps week number + ISO Monday date. Single line. Acts as both "where am I" and "what week is this archive". Example: `WEEK 17 · 20 APR 2026`.
2. **Context switch.** Two words: `Work` and `Personal`. Underline marks the active one (no pills, no dots, no colored backgrounds). Small-caps, same line as dateline on desktop, stacked on narrow.
3. **Week goal.** One serif line, large (~1.5rem), full-width-ish (max 65ch for reading). If empty, a hairline rule with a small-caps placeholder: `— add the week's goal —`. Click to edit in place.
4. **A single hairline horizontal rule.** Marks the transition from "the week" to "the days".
5. **Days strip.** Five equal columns on desktop, two on tablet, stacked on mobile. Each column:
   - Day name (small caps, e.g. `MON`)
   - A hairline rule under it
   - One active goal (serif, ~1.0625rem) or the subtle add affordance
   - Below, a quieter ledger of done items for that day (same serif, in `--ink-faint`, struck through with a thin rule — not crossed out decoratively)
6. **Week-done ledger.** At the bottom: `Completed` small-caps label, a hairline rule, and the week-goal's done state if present. Sunk paper (`--paper-sunk`), not a boxed card.
7. **Week nav.** `← previous week` and `next week →` as lowercase text links at the very bottom, ink-muted. Small caps for the "WEEK 16", "WEEK 18" labels. No arrows-as-chrome.

**What's gone:**
- All `box-shadow` on cards.
- All colored backgrounds except paper and paper-sunk.
- All rounded boxes around content (goal cards become typographic lines with hairline rules, not pill-shaped boxes).
- The `#3B82F6` blue everywhere.
- The `.tabs` circle-dots — replaced with the underlined word toggle.
- Drop-zone dashed borders — replaced with a single hairline rule above the done ledger.

**Rhythm:** spacing varies deliberately. The week goal sits in a quieter region with more air (2.5rem top margin). The days strip is denser. The week-done ledger is again airier. Monotone padding is banned (per shared laws).

## 6. Key States

| State | What the user sees | What they feel |
|---|---|---|
| **Default, live week with goals** | Dateline, active context, week goal, five days with goals, done ledger | Oriented. "This is my week." |
| **Empty week (Monday fresh)** | Dateline, active context, a small-caps placeholder rule where the week goal goes, five empty day columns with subtle add affordance under each day label | "Here's a blank page." No onboarding, no welcome copy. |
| **Week goal set, days still empty** | As default but four-five days show only the day name + add affordance | Non-judgmental. The week can be planned gradually. |
| **Mid-week, some days done** | Active goals in `--ink` above hairline, done goals below it in `--ink-faint` with a short strike rule | A visible record of what's been closed, quietly. |
| **Friday end-of-day, all done** | All goals appear below their day rules in `--ink-faint`, the active area of each column is empty, the week-done ledger has the week goal recorded | Finished, not celebrated. |
| **Archive week (read-only)** | Same layout, `--ink-muted` bodies throughout, the dateline leads with `WEEK 16` and the Monday date prominently, no edit affordances, no add affordances, no drag cursor | "I am looking at a past week. This is a record." |
| **Drag in progress** | The dragged goal lifts slightly (transform, not shadow), the target zone's hairline rule subtly thickens from 1px to 2px | Spatial feedback without decoration. |
| **Editing a goal (contenteditable focused)** | The goal text gets a hairline underline (like a writing line), cursor is text caret | Feels like writing, not form-filling. |
| **The `/pr` page** | Existing mono essay layout, but paper/ink tokens swapped to match the new system, accent updated from `#0a4f8a` (blue) to `--accent` oxblood | Part of the same publication. |

## 7. Interaction Model

Preserved (must not regress):
- Drag a goal → drop zone → marked done (HTMX round-trip returns partial)
- Click goal text → contenteditable focus → blur or Enter → save (HTMX PUT returns partial)
- Click empty add affordance → spawns a new editable goal
- Click `Work` / `Personal` → full page reload with `?context=`
- Click `← / →` week nav → full page reload with `?week=`

Added (for a11y, per PRODUCT.md):
- Each goal gets a focusable "mark done" affordance (a small-caps text button below the goal: `mark done`, appears on focus or hover, invokes the same endpoint drag does). Keyboard users are not second-class.
- Tab order: dateline skipped, context switch first focusable, then week goal, then Mon→Fri goals top-to-bottom, then done ledger links, then week nav.
- Respect `prefers-reduced-motion` — disable the drag lift transform, swap the underline draw transitions for instant state changes.

Micro-interactions (all 150–250ms, ease-out, per product reference):
- Hover on a goal: ink deepens slightly, no box-shadow, no translation.
- Context underline active-change: the underline slides from one word to the other (transform: translateX on a single pseudo-element, not layout animation).
- Drag lift: 2px translateY, 1° rotate, opacity 0.85. No shadow.

## 8. Content Requirements

All microcopy nouns/verbs, per PRODUCT.md principle 5 and brand personality:

| Surface | Current | Proposed |
|---|---|---|
| Context tabs | circle dots | `Work` / `Personal` |
| Week label | `Week` | `WEEK 17 · 20 APR 2026` (small caps dateline) |
| Add week goal | empty dashed box | hairline rule with small caps: `— add the week's goal —` |
| Add day goal | empty dashed box | small caps: `— add —` under day rule |
| Done ledger label | `Completed` | `COMPLETED` (small caps) |
| Week nav | `<` / `>` | `← week 16` / `week 18 →` (lowercase, muted) |
| Mark done (keyboard) | *(none)* | `mark done` (small caps, text button) |
| Archive badge | *(none)* | `ARCHIVE · WEEK 16` dateline treatment |

No empty-state illustrations. No welcome messages. No "Great job!" text anywhere. No emoji. No exclamation marks.

Realistic content ranges (observed + assumed):
- Week goal: 3–80 characters, Ukrainian or English
- Day goal: 3–60 characters
- Done ledger per day: 0–3 items typical, 5 max (since only 1 day-goal at a time; "done" fills from iterations across the week)
- Week number label: always 2-digit (01–53) + ISO Monday

## 9. Recommended References

During implementation, pull these impeccable reference files:

- `reference/product.md` (already loaded) — for component-state completeness (every interactive element has default/hover/focus/active/disabled/loading/error).
- `reference/typeset.md` — at build time, for locking the Fraunces scale, tracking, and opsz mappings.
- `reference/layout.md` — for the varied-spacing rhythm across the three vertical zones.
- `reference/animate.md` — for the drag lift and underline slide micro-interactions.
- `reference/harden.md` — after first build, for the reduced-motion and keyboard-alternative coverage.
- `reference/critique.md` — after first build, for a heuristic pass before shipping.

## 10. Open Questions

Deliberately left open for implementation to resolve:

1. **Font delivery:** self-host Fraunces WOFF2 (one network round trip saved, full control) or use Google Fonts CDN (simpler)? Self-host is more editorial in spirit; CDN is less code. Decide during build based on current app deploy simplicity.
2. **Small caps source:** Fraunces has real small caps via `font-feature-settings: "smcp"` — use those, not `text-transform: uppercase` with tracking. Verify Cyrillic small caps render correctly (Fraunces should support them; if not, fall back to `text-transform: uppercase` for Cyrillic strings specifically).
3. **`/pr` page accent:** does the blue→oxblood swap make the launch post feel meaningfully different, or should `/pr` keep its own accent since it's a distinct surface? Decide with eyes on both pages side by side.
4. **Date format on the dateline:** `20 APR 2026` or `20.04.2026` or `APR 20`? The first reads most like an editorial dateline; the second is more Ukrainian-convention. Default to the first but let Oleksandr override during build.
5. **Keyboard "mark done" affordance placement:** does `mark done` appear always below the goal (adds visual weight) or only on keyboard focus (cleaner but less discoverable)? Prefer the second, verify in testing.
6. **DESIGN.md generation:** should happen **during** the build (as tokens get locked), not before. Run `/impeccable document` after the first pass ships.
