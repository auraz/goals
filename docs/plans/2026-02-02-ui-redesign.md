# Goals Tracker UI Redesign

Modern, clean UI with drag-to-complete and inline editing.

## Problems Addressed

1. Test data clutter ("Complete me" in data.json)
2. No clear visual separation for completed daily goals
3. Text inputs instead of editable cards
4. Plain/cluttered appearance

## Layout

```
┌─────────────────────────────────────────────────────────────────┐
│  WEEK                                                           │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Goal text                                          [drag]│   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘

┌───────────┬───────────┬───────────┬───────────┬───────────┐
│    Mon    │    Tue    │    Wed    │    Thu    │    Fri    │
├───────────┼───────────┼───────────┼───────────┼───────────┤
│  ┌─────┐  │           │           │           │           │
│  │Task │  │  + Add    │  + Add    │  + Add    │  + Add    │
│  └─────┘  │           │           │           │           │
│  ─ ─ ─ ─  │  ─ ─ ─ ─  │  ─ ─ ─ ─  │  ─ ─ ─ ─  │  ─ ─ ─ ─  │
│  ░done░   │           │           │           │           │
└───────────┴───────────┴───────────┴───────────┴───────────┘

┌─────────────────────────────────────────────────────────────────┐
│  ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─   │
│  ░░░ "Completed week goal" ░░░                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Visual Design

**Colors:**
- Background: `#F8FAFC`
- Cards: `#FFFFFF` with shadow
- Accent: `#3B82F6` (blue)
- Text: `#1E293B`
- Completed: `#E2E8F0` bg, `#94A3B8` text
- Drop zone: `#CBD5E1` dashed border

**Cards:**
- 8px border radius
- Shadow: `0 1px 3px rgba(0,0,0,0.1)`
- Padding: 12px 16px
- Hover: shadow increases

**Typography:**
- Font: system-ui
- Headers: 14px, semibold, uppercase, muted
- Goal text: 16px, normal
- Labels: 12px, uppercase, muted

## Interactions

**Adding:**
- Click "+ Add" in empty slot
- Card appears with editable text
- Enter to save, Escape to cancel

**Editing:**
- Click goal card
- Text becomes contenteditable
- Enter/blur to save, Escape to revert

**Completing (drag):**
- Drag goal card downward
- Drop zone highlights on hover
- Release to complete
- Goal animates to drop zone, becomes greyed

**Tech:**
- HTML5 Drag and Drop API
- htmx POST after drop
- CSS transitions for animations

## Data Model

```json
{
  "week_goal": {"text": "..."},
  "week_done": {"text": "..."},
  "days": {
    "mon": {"goal": {"text": "..."}, "done": [{"text": "..."}]},
    "tue": {"goal": null, "done": []},
    "wed": {"goal": null, "done": []},
    "thu": {"goal": null, "done": []},
    "fri": {"goal": null, "done": []}
  }
}
```

Changes from current:
- Remove unused `completed` field
- `week_done` is single object or null (not array)

## Files to Modify

| File | Changes |
|------|---------|
| `goals.py` | `week_done` is `null` not `[]` |
| `main.py` | `/week/complete` replaces instead of appends |
| `templates/index.html` | New layout with bottom drop zone |
| `templates/partials/week_section.html` | Remove week_done, add drag |
| `templates/partials/day_column.html` | Drag/drop, inline editing |
| `static/style.css` | Complete redesign |
| `static/app.js` | New - drag/drop, inline editing |
| `data.json` | Clear test data |
