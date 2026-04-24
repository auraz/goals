# Product

## Register

product

## Users

One user per deployment — Oleksandr, an engineering manager based in Kyiv. Opens the app in the morning at a desk, usually with coffee, to look at the week ahead and to mark things done through the day. Runs it again in the evening or end-of-week to reflect. Ukrainian and English reader.

The repo is public and built to be forked. Anyone who wants the same shape for themselves can run their own instance. This is not a hosted product: no accounts, no multi-tenant data, no support, no invitations. One deployment, one user, per fork. Sharing a deployment is not a feature and will not become one.

## Product Purpose

A private weekly planner that holds a small, deliberate set of commitments: one work goal and one personal goal per week, each with up to five daily sub-goals (Mon–Fri). Dragging a goal to the drop zone marks it done; completed weeks archive themselves each Monday. The product exists to keep a week honest and legible at a glance — not to track productivity, not to gamify habits, not to project a self-image. It succeeds when opening it feels like reading a quiet weekly bulletin rather than logging into a tool.

## Brand Personality

Three words: considered, quiet, personal.

The voice is first-person and direct. No exclamations, no encouragement copy, no "Great job!" affirmations, no streaks, no coach persona. Labels are nouns and verbs — "Work", "Done", "Add" — not micro-sentences. Empty states are matter-of-fact, not cheerful. The interface should feel like something a thoughtful person made for themselves, not something a company shipped.

## Anti-references

Explicitly not:

- Generic SaaS dashboards — blue accent on white cards, slate neutrals, shadow boxes, Inter everywhere. The current state of this app is the anti-reference.
- Corporate productivity tools — Asana, Monday, ClickUp, Notion-as-project-manager. Cluttered toolbars, rounded blue CTAs, sidebars, breadcrumbs.
- Gamified habit trackers — streaks, confetti, XP, mascots, cartoon illustrations, progress rings as decoration.
- Dark IDE / terminal aesthetic — monospace everywhere, neon on black, code-editor chrome, "hacker" framing.
- AI-generated SaaS homepage chic — gradient text, glassmorphism, hero-metric templates, identical icon-card grids.

## Design Principles

1. **Personal bulletin, not product UI.** The page should read more like a page in a weekly magazine or a personal journal than a dashboard. Hierarchy comes from typography and rhythm, not from panels and chrome.
2. **Typography carries the interface.** Scale, weight, and spacing do the work that borders, shadows, and colored buttons would do in a generic app. If a visual element can be removed without losing meaning, remove it.
3. **Earned calm.** Nothing animates to grab attention. Nothing pulses, nothing notifies, nothing upsells. The interface is ambient — glanceable in the morning, closable without friction.
4. **Single-user honesty.** No settings pages, no account menus, no "Welcome back", no empty-state illustrations about getting started. The user already knows what this is. Don't re-introduce it.
5. **Done is quiet.** Completing a goal is the normal case, not a celebration. Completed goals recede visually — they still exist as a record of the week, but they don't compete with what's still open.

## Accessibility & Inclusion

- WCAG 2.1 AA contrast for body text and interactive elements.
- Respect `prefers-reduced-motion` — the drag-to-done interaction has a subtle motion path; collapse it to an instant state change when reduced motion is set.
- Keyboard-reachable: editing a goal, marking done, navigating between weeks, and switching Work/Personal should all be possible without a mouse. Drag-and-drop is the primary interaction but must have a keyboard-accessible alternative for marking done.
- Ukrainian and English text must render with identical hierarchy — type choices need full Cyrillic coverage.
- Color is never the sole carrier of state (done vs. open, active vs. archived week). Weight, opacity, or glyphs must also carry the signal.
