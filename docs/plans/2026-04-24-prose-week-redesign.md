# Design Spec — Prose Week Redesign

**Date:** 2026-04-24
**Branch:** main (spec only — implementation branch TBD)
**Supersedes:** parts of `docs/plans/2026-02-02-ui-redesign.md` (the two-context tabbed board model)

## Problem

Goals currently splits Work and Personal onto two separate screens, switched via tabs (or the bottom dot switcher per commit `ab019d4`). The author wants to keep the distinction but stop seeing it on different screens. Target intent (from brainstorming, confirmed):

1. Reduce tab-switching friction.
2. Make imbalance visible at a glance (e.g. "all work, no personal this week").
3. Stop the small fiction that work and personal are different weeks — they are the same week.

Four candidate layouts (stacked rows per day, typographic only, side-by-side columns, flat color-accented) were rejected in brainstorming as "too low-dimensional — still a grid." The accepted reframe: the week is prose, not a grid.

## Decision

Replace the two-context grid with a single editorial bulletin rendered as prose. Work vs Personal distinction lives inside the prose as italic tokens. Done lives inside the prose as strike-through tokens. Each weekday is a paragraph, not a task list.

Composite intent weighting from the brainstorming session: 60% prose form, 20% time-awareness (today reads heavier, past fades), 20% unresolved (distributed across the rest).

## New Data Model

```
{
  "week_start": "2026-04-20",
  "week_goal": "Ship v2 pricing, *finish the bookshelf*.",
  "days": {
    "mon": "Perf convos ran long; staging bug worked itself out. ~~Sanded two of three shelves~~.",
    "tue": "~~Finalized pricing copy~~. Legal signs off tomorrow.",
    "wed": "*Vet for Yoda* — clean bill of health.",
    "thu": "1:1s with Artur and Vova. Still on the list: legal sign-off, *the last shelf*.",
    "fri": "Plan: close the week, *short run before sundown*."
  },
  "history": [ <past week blobs in the same shape, newest first> ]
}
```

Key changes from current model:

- No top-level `work` / `personal` split. One blob, one week.
- `days[d]` is a string, not an object. No more `goal` field, no more `done[]` array.
- `history` is a flat list (not split by context). Each entry is one past week blob.
- Distinction lives inside the prose via two markdown tokens only:
  - `*phrase*` → italic (personal)
  - `~~phrase~~` → strike (done)
  - Nothing else rendered as markup — backticks, headers, links, bold all literal.

## Typography & Time-Awareness

**Inside the prose — two tokens:**

| Token | Rendered | Semantic |
|---|---|---|
| `*phrase*` | `<em>` | personal |
| `~~phrase~~` | `<s>` | done |

Nesting allowed both directions: `*~~sanded shelves~~*` and `~~*vet for Yoda*~~` both render as personal + done.

**Outside the prose — three states per day, computed from `date.today()`:**

| State | When | Treatment |
|---|---|---|
| past | day index < today's weekday | `color: ink-faint` (`oklch(62% 0.01 80)`), day-name faded |
| today | day index == today's weekday | `color: ink` full, day-name in `accent` oxblood, `font-weight: 500` |
| future | day index > today's weekday | `color: ink-muted` (`oklch(45% 0.015 80)`), neutral day-name |

- Weekend (Sat/Sun): no "today" state. Saturday → all 5 render as past. Sunday → same.
- Archived weeks (`/?week=N` for N≥1): time-awareness disabled. All days render as past. No "today."

`accent` color (oxblood, `oklch(42% 0.12 25)`) is now reserved for exactly one job: today's day-name. Nothing else uses it.

## Edit Interaction

Each editable region (weekline + each day) is independently editable. HTMX-style partial swap pattern preserved.

**Idle → Editing:**
- Click anywhere in a day's paragraph or the weekline → rendered HTML is replaced by a `<textarea>` containing the raw markdown string (tokens visible).
- Empty day renders as a faint em-dash placeholder; clicking opens an empty textarea.

**While editing:**
- Minimal 2-button toolbar inline above the textarea: `[italic]` `[done]`.
- Selecting text + clicking `italic` wraps in `*...*` (toggles — unwraps if already wrapped).
- Selecting text + clicking `done` wraps in `~~...~~` (toggles).
- Keyboard shortcuts: `⌘I` italic, `⌘D` done.
- Typing tokens manually also works — they are the source of truth.

**Editing → Idle:**
- Click outside textarea OR `⌘↵` → autosave. Fires `PUT /day/{day}` (or `PUT /week/goal`), server renders, HTMX swaps partial.
- `Esc` → cancel, revert to last saved value.

## Server Endpoints

Six endpoints collapse to two mutations plus the index.

| Old endpoint | Fate |
|---|---|
| `GET /` | stays (renders the bulletin) |
| `GET /pr` | stays (public launch post, unchanged) |
| `POST /week/goal`, `PUT /week/goal`, `POST /week/complete` | replaced by `PUT /week/goal` |
| `POST /day/{day}/goal`, `PUT /day/{day}/goal`, `POST /day/{day}/complete` | replaced by `PUT /day/{day}` |

New mutation endpoints:
- `PUT /week/goal` — body: `text=<raw markdown>`. Stores, returns rendered weekline partial.
- `PUT /day/{day}` — body: `text=<raw markdown>`. Stores, returns rendered day partial.

Context parameter (`?context=work|personal`) removed from all endpoints. Week parameter (`?week=N`) stays on `GET /` for history browsing.

## Rendering Pipeline (server-side)

`goals.render(text: str) -> str`, pure function:

1. Escape HTML (`<`, `>`, `&`, `"`, `'` → entities). Prevents XSS.
2. Apply strike regex: `~~([^\n]+?)~~` → `<s>\1</s>`
3. Apply italic regex: `\*([^*\n]+?)\*` → `<em>\1</em>`
4. Return result.

Pure Python, no JS for rendering. Markdown tokens are not stripped from the stored string — they are the data. The textarea shows them; the rendered partial hides them.

## Validation & Error Handling

| Scenario | Behavior |
|---|---|
| Upstash unreachable on load | Return `get_empty_data()` (existing fallback) |
| Upstash unreachable on save | Raise; user sees 500. No silent drop. |
| Malformed tokens (`*unclosed`) in stored prose | Render literal; no error |
| Corrupt JSON in Redis | Return empty blob; log warning |
| PUT body empty | Valid — stores empty string for that region |
| PUT body contains raw HTML | Escaped. No sanitization library needed. |
| PUT to invalid day slug | 400 (existing behavior) |

## Migration

**One-time script** `migrate.py`, not part of app runtime. Runs once against live Upstash key. Converts current two-context blob to new shape.

Per-week conversion rule:

```
new.week_goal = join_with_italic(work.week_done, work.week_goal, personal.week_done, personal.week_goal)
  where:
    work.week_done items → "~~{text}~~" (roman, struck)
    work.week_goal item  → "{text}" (roman)
    personal.week_done items → "*~~{text}~~*" (italic, struck)
    personal.week_goal item  → "*{text}*" (italic)
    joined with ". " between, trailing period

new.days[d] = join(work.days[d].done[*] as "~~{text}~~",
                   work.days[d].goal as "{text}",
                   personal.days[d].done[*] as "*~~{text}~~*",
                   personal.days[d].goal as "*{text}*")
  joined with ". " between
```

**History merge:** existing `history.work` and `history.personal` are two parallel lists of weeks, each keyed by `week_start`. Migration pairs them by `week_start`, converts each pair into one new-shape week, sorts descending. Orphan weeks (in only one context) pair with an empty counterpart.

**Rollout (ordered, no feature flag — single user, single deployment):**
1. Ship new code + `migrate.py` on a branch. Test locally against a synthetic fixture.
2. Snapshot current prod Redis blob to a local `.json` file (curl against Upstash REST GET with the prod token).
3. Run `migrate.py` locally against the snapshot, inspect output, commit the script.
4. Run `migrate.py` pointed at live Upstash to overwrite the prod key with the new shape.
5. Merge + deploy immediately after step 4. Old-shape reads would fail schema, so the gap between step 4 and step 5 is the downtime window — seconds, typically.
6. Keep the pre-migration JSON snapshot for 7 days, then delete.

## Testing

**New tests in `goals_test.py`:**

```
test_renderer_empty_string
test_renderer_plain_text_unchanged
test_renderer_italic_token
test_renderer_strike_token
test_renderer_nested_strike_wraps_italic
test_renderer_nested_italic_wraps_strike
test_renderer_unclosed_token_renders_literal
test_renderer_escapes_html
test_renderer_ignores_other_markdown

test_classify_past_days
test_classify_today
test_classify_future_days
test_classify_weekend_all_past
test_classify_archived_week_all_past

test_check_week_reset_archives_old_week
test_check_week_reset_skips_empty_week
```

**New / updated tests in `main_test.py`:**

```
test_no_auth_returns_401                   # unchanged
test_wrong_password_returns_401            # unchanged
test_valid_auth_returns_200                # unchanged

test_put_week_goal_saves_prose
test_put_week_goal_renders_tokens_in_response
test_put_day_saves_prose
test_put_day_renders_tokens_in_response
test_put_day_invalid_slug_returns_400

test_index_today_gets_today_class
test_index_past_days_get_past_class
```

**Dropped:**
- `test_set_week_goal`, `test_complete_week_goal`, `test_set_day_goal` (old CRUD-per-action pattern).

**Migration tests** in `migrate_test.py` (checked in, deleted after prod migration runs):

```
test_migrate_sample_data_json_converts_correctly
test_migrate_preserves_week_start
test_migrate_merges_parallel_history_lists
test_migrate_handles_empty_personal_context
test_migrate_handles_completed_week_goals
```

**New dev dep:** `freezegun` for day-classifier date tests.

## Alignment with PRODUCT.md

| PRODUCT.md principle | Status |
|---|---|
| "Personal bulletin, not product UI" | strengthened — prose form is literal bulletin shape |
| "Typography carries the interface" | strengthened — italic + strike + weight do all the work |
| "Earned calm. Nothing animates." | preserved — no motion changes |
| "Single-user honesty." | preserved — no multi-user surface added |
| "Done is quiet." | preserved — strike + fade, no celebration |
| "Drag to complete because clicking a checkbox feels like nothing" | **violated — drag goes away, replaced by click-to-toggle strike.** Mitigation: click-to-toggle-strike preserves the "moving to a different place" metaphor via typographic state change. |

## NOT in Scope

Explicitly excluded. Do not add these during implementation or in follow-up PRs without a new spec:

- Search across history.
- Tags, labels, or any metadata beyond the two prose tokens.
- Rich-text editor controls (bold, lists, headers, links).
- Mobile-specific layout changes.
- Export to Markdown / JSON / anything (data is already markdown-ish in Redis).
- Weekend days (Sat/Sun). The form is Mon-Fri. Preserved.
- Reflection / journal / free-text-outside-goals separate field. The prose IS the journal.
- Any form of AI assistance, suggestions, or autocomplete.
- Multi-week view. One week at a time, history read-only.
- Collaboration, sharing, comments. Single-user per deployment.

## Open Questions Deferred

Intentionally not resolved in this spec. Pick up if/when relevant:

- Mobile edit gesture. Textarea + tap-outside-to-save works but the toolbar may be cramped. Address if observed.
- Keyboard shortcut conflicts (`⌘I`, `⌘D`) on macOS with browser defaults. Verify during implementation.
- Whether `PUT /day/{day}` should also accept HTMX headers for partial routing. Default: body `text=...`, returns HTML partial.
