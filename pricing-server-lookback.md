# Pricing Server Lookback

The Pricing Server Runs tab: a second top-level tab on the Options Settlement UI
that exposes every 30-second pricing server run leading up to a settlement
snapshot, lets the EST inspect any of them, and lets them re-source the whole
settlement run from one. Comprises the run grid (12 series rows × N run
columns), the time-range control and its hour-at-a-time paging, the two jump
buttons, run selection and the `Stage LDC override` action, the pricing-engine
emergency fallback, the staged/revert banners on both tabs, and the read-only
historical drill-down.

The tab exists because the pricing server accumulates a better surface than the
pricing engine's own LDC. The engine always produces a curve — where a series
can't fit, it falls back to that series' previous ITD or EOD run wholesale. The
pricing server instead re-fits every 30 seconds and LDCs **only the series that
need it, only as far back as they need to go**, so by 1:59:30 PM the server's
most recent run carries the freshest per-series SABR fit available anywhere in
the session. Falling back to it beats falling back to the 10:30 engine run.

The override this tab stages replaces the settlement run for **all 12 slices at
once**. Per-slice re-sourcing is deliberately not offered — see
[§ Whole-settlement scope](#whole-settlement-scope). Per-strike and per-price
overrides remain the Slice Review screen's job, described in
[`user-edit-controls.md`](user-edit-controls.md); the cell paint inside the
drill-down follows
[`validation-and-conditional-formatting.md`](validation-and-conditional-formatting.md).

## Pricing engine vs. pricing server

| | Pricing engine | Pricing server |
|---|---|---|
| Cadence | Once per snapshot (10:30 ITD, 2:00 EOD) | Every 30 seconds through trading hours |
| Fit failure behaviour | LDCs the series to its previous ITD/EOD run | Re-fits next run; LDCs only the series that fail, only as far as needed |
| Granularity of the fallback surface | Whole prior snapshot | Per-series, accumulated forward |
| Hard input requirement | — | A futures price (mid or theo). No live swap curve or no populated order books → no run at all |
| Resilience | Always emits | Emits only when priceable — but what it emits is fresher per series |

**The key asymmetry.** A 2 PM engine LDC sends a failing series back four hours
to 10:30. The 1:59:30 server run sends the same series back thirty seconds, or
to whatever the last good fit for *that series* was. Both are "an LDC"; they are
not the same quality of surface.

**The corner case that keeps the engine alive.** The server's futures-price
requirement is a real dependency, not a theoretical one. With no live swap curve
or no populated order books there is no futures price, and the server emits
nothing to fall back to. That case is what
[§ Case 3 — emergency engine fallback](#case-3--emergency-engine-fallback) is
for.

## The three LDC targeting rules

Applies when any series in the snapshot's pricing engine run needs an LDC.
Exactly one of these resolves the whole settlement.

1. **Auto-default.** All series LDC to the last pricing server run before the
   snapshot — the 1:59:30 PM run for an EOD snapshot, the 10:29:30 AM run for
   ITD. This is the accumulated-best-surface case and the expected outcome on a
   normal day. No operator action.
2. **Manual selection.** The operator picks a specific prior run from the grid;
   all 12 series fall back to that run. See
   [§ Run selection and Stage LDC override](#run-selection-and-stage-ldc-override).
3. **Emergency engine fallback.** No futures price was available, so no server
   run exists to target. All 12 series fall back to the last pricing engine run
   — current behaviour, retained as an escape hatch. See
   [§ Case 3 — emergency engine fallback](#case-3--emergency-engine-fallback).

**All series share one snapshot.** Whichever case applies, every series falls
back to the *same* run. Snapshots are never mixed across series within one
settlement. This is the constraint that makes the override a single decision
rather than twelve.

**Sequencing.** Rules 1–3 are the *next* version's logic. Version 1 of the
pricing server ships first and runs alongside the pricing engine for 1–3 weeks
so its output can be validated against the engine's; the LDC targeting switch
happens after that window, not with the v1 deploy. Until then this tab is
inspection plus manual override — rule 1's automatic behaviour is not yet the
system default.

## Whole-settlement scope

**What it does:** A staged override re-sources all 12 slices from one run. There
is no per-slice run selector, no per-slice checkbox column, and no mixed-run
settlement state.

**Why:** the surfaces are jointly calibrated within a run — futures prices, seed
selection and the vol fits share a timestamp. A settlement assembled from a 1:47
2Y and a 1:59 10Y is not a snapshot of anything that existed in the market.
Operators who need one slice fixed reach for price overrides on the Slice Review
screen instead
([`user-edit-controls.md`](user-edit-controls.md)), which are per-strike and
carry their own audit trail.

## The run grid

**What it does:** One row per series (12 rows, fixed order matching the home
Slice Readiness Overview), one three-column group per pricing server run.
Newest run is leftmost; the grid reads backward in time as it scrolls right.

**Frozen left block.** Four elements stay pinned during horizontal scroll: the
row number, the series code, and the three-column **Current run** group showing
what the live settlement snapshot holds for that series. The Current run group
carries a heavy right border — everything to its right is a historical
alternative to what it shows. The comparison the operator is making is always
"this run vs. what I have now", so the baseline never scrolls away.

**Per-run columns.** Each run contributes three columns:

| Column | Contents | Notes |
|---|---|---|
| **Fit** | `SABR` or `LDC` chip | SABR = fitted from live seeds in that run. LDC = that series was carried forward in that run. |
| **Strikes w/ orders** | Integer | Total strikes with any order present. |
| **Usable seeds** | `usable / with-orders` | Strikes whose orders passed the seed criteria over the total with orders. On an LDC cell the numerator collapses toward zero — this is the column that explains *why* the fit failed. |

**Chip colours.** SABR is green, LDC is amber, per the legend above the grid.
The `colorSafe` prop swaps both to a blue/orange pair for operators who can't
separate the default hues; nothing else in the tab changes.

**All-SABR runs are marked.** A run where all 12 series fit SABR gets a green
top rule and a tinted header. Scanning the header band alone tells the operator
where the clean runs are without reading a single cell.

**Selected run.** The selected column's header and all 12 of its cells take a
blue tint, so the selection is legible at any scroll position within the page.

**Example:** At 2 PM, `YIWV6` (5Y-Oct) shows `LDC` in the Current run block with
`0/63` usable seeds. Scrolling right, its cells stay `LDC` for the first 31
columns, then flip to `SABR` at 1:44:30 with `59/63`. The operator now knows
exactly how stale a fallback for that series would be and what the seed count
was when it last fit.

**Data source:** Per-run, per-series fit status, order counts and seed counts
from the pricing server's run output. The Current run block reads the active
settlement snapshot for the `(date, instance)`.

## Time range control

Runs are bounded to **trading hours** — not RTH — and, within that, to the
periods where a futures price existed. A gap in the columns is not a rendering
artefact: it is a window where the server could not produce a run.

### Relative bands

Four chips — `Last hour`, `1–2 hours ago`, `2–3 hours ago`, `3–4 hours ago` —
each covering exactly one hour, measured **backward from the instance's
snapshot time**, not from wall-clock now. On an EOD instance `Last hour` is
1:00:00–2:00:00 PM; on an ITD instance it is 9:30:00–10:30:00 AM. The anchor is
stated in the toolbar ("relative to 2:00:00 PM EOD snapshot") so the operator
never has to infer it, and switching instance re-anchors every band and clears
the current selection.

`Last hour` is the default and the band the EST wants on a normal day.

### Custom range

The `Custom…` chip reveals a From/To pair, a `Go` button, a match count and
`Reset`.

- **Explicit apply.** Typing in the fields does nothing until `Go` is pressed.
  Live filtering was rejected: the range is two fields, and re-querying on every
  keystroke produced a grid that reshuffled mid-entry. Until `Go` is pressed the
  count reads `press Go`; after, it reads the number of runs matched. `Go` is
  disabled when the entered range is already the applied one.
- **30-second granularity.** Both fields expose seconds and commit only on `:00`
  or `:30`. Any other value snaps to the nearest 30-second mark on commit —
  there is no run between the marks, so there is no range that could
  meaningfully select one.
- **Snapshot clamp.** Neither field accepts a time later than the instance's
  snapshot. The inputs carry a hard `max` at the anchor, a later value snaps
  back to the anchor on commit, and the applied range is clamped again before
  filtering. When a clamp fires, an amber note appears inline: *"Clamped to the
  EOD snapshot (2:00:00 PM). Runs after the snapshot cannot be LDC targets."*
- **Why the clamp is hard.** LDC to a run *after* the snapshot is a
  look-ahead — it prices a 2 PM settlement from information that didn't exist at
  2 PM. It breaks the model, and it is not to be built as a first-class feature
  even behind a confirmation. The relative bands only look backward by
  construction; the clamp is what closes the same hole on the custom path.
- **Reset** drops both the entered and applied range and returns to the default
  one-hour window ending at the anchor.

**Example:** On OPTITD-EDIT (10:30 AM snapshot) the operator types `11:15:00`
into `To`. The field snaps to `10:30:00`, the amber clamp note appears, and `Go`
loads 9:30:00–10:30:00.

### Paging

One page = one full hour of runs, 120 columns at 30-second cadence. `‹ Newer`
and `Older ›` step one page; at a band boundary they roll into the adjacent band
rather than dead-ending, so the operator can walk continuously from the snapshot
backward through the whole lookback window with one button. The page indicator
counts across all bands (`Page 2 of 4`), not within the current one. A custom
range pages within itself.

The `pageSize` prop caps columns per page (20–120, default 120) for narrower
displays; the band arithmetic follows it automatically.

## Jump buttons

Two shortcuts that locate a run, switch to whichever band and page contains it,
select it, and scroll it into view.

### `⇤ Most recent all-SABR run`

**What it does:** Finds the newest run in which all 12 series fit SABR. This is
the "clean surface" target — no series is carried in it.

**When to reach for it:** the operator wants the most recent moment where the
whole book was priceable, accepting more staleness in exchange for no fallback
anywhere.

### `⇤ Last run where current-LDC slices were SABR`

**What it does:** Reads which series are *currently* falling back, then finds the
newest run in which **all of those** fit SABR. Series that are already fine in
the current run are ignored entirely — they don't constrain the search.

**Why it usually beats the all-SABR button:** a single chronically illiquid
series can push the last all-SABR run hours back. If that series isn't one of
the ones failing right now, its history is irrelevant to the decision. This
button answers the question the operator actually has: *how far back do I have
to go to fix what's broken?*

**Example:** Three series are on LDC in the current 2 PM run — `YITV6`, `YIWV6`,
`YIYX6`. The last all-SABR run was 1:42:30 (held back by `YITQ6`, which is fine
right now). The last run where those three specific series were all SABR is
1:52:30. The second button lands the operator ten minutes fresher on a run that
solves every problem they have.

**Data source:** Both scan the loaded run set newest-first for the first match;
neither stages anything — they select and navigate only.

## Run selection and Stage LDC override

**What it does:** Each run header carries a radio button. Selecting one arms the
override; `Stage LDC override` commits it. The staged run replaces the
settlement run for all 12 slices and the view switches to the Settlement Run
tab so the operator lands on the consequence of their action.

**Selection state:** Before selection the toolbar reads *"Select a run column
(radio) to stage an LDC override — the whole settlement run is re-sourced from
that timestamp."* After selection it names the timestamp and states the scope:
*"Selected run: 1:52:30 → replaces the settlement run for all 12 slices."* The
scope is restated at the point of action rather than assumed.

**On stage:**

- A green banner appears on the Pricing Server Runs tab naming the source run.
- The Settlement Run tab header's source line changes from *"12 slices · written
  7/27/2026, 2:00:04 PM"* to *"12 slices · sourced from pricing server run
  1:52:30 (override)"*.
- Every row's SABR flag repopulates from that run — series that were
  `FALLBACK_PREV_VOL_CURVE` and fit SABR in the staged run flip to `OK`, and
  vice versa.
- The Overrides / Pending column reads `1 / 0` on every row.
- An amber `Overridden run` banner explains the substitution and repeats that a
  run override applies to the whole settlement.

**Gating:** the radios, `Stage LDC override` and `Submit settles` are all
disabled on view-only instances — see [§ Instances](#instances).

**Data source:** Operator selection; the staged run's per-series output replaces
the snapshot's for the settlement view.

## Case 3 — emergency engine fallback

**What it does:** The `⚠ Fall back to last pricing engine run` button stages an
LDC of all 12 slices to the last pricing engine run instead of to a pricing
server run. Amber-styled and separated from the jump buttons by a rule, so it
never reads as a third navigation shortcut.

**Target resolution:** decided by the instance's type, not by operator choice.

| Instance type | Target |
|---|---|
| EOD | The 10:30 ITD pricing engine run from the same session |
| ITD | The prior session's 2 PM EOD pricing engine run |

**When to reach for it:** no futures price was available, so the pricing server
produced no run to target and cases 1 and 2 have nothing to select. This is the
current pre-server behaviour, kept as the floor under the new logic.

**On stage:** an amber banner on the lookback tab names the target run and date;
the Settlement Run tab's source line reads *"12 slices · all LDC to pricing
engine run ITD 10:30:00 AM 7/27/2026 (emergency fallback)"*; every row's SABR
flag reads `FALLBACK_PREV_VOL_CURVE`, since by definition nothing in the
settlement is freshly fitted. Staging it clears any pricing-server selection —
the two fallback paths are mutually exclusive, and the last action taken wins.

**Example:** The swap curve is down at 1:50 PM; no futures prices, no server
runs after 1:49:30, and the 2 PM engine run needs LDCs it can't source. The
operator clicks the button. All 12 slices LDC to ITD 10:30:00 AM on 7/27/2026,
and the amber banner on the settlement tab states exactly that.

**Data source:** Operator action; target derived from the active instance's
type and session.

## Revert

**What it does:** Drops the staged override — server-run or engine — and
restores the instance's original snapshot. Available in three places:

- On the green (server-run) staged banner: `Revert to original EOD run`.
- On the amber (engine) staged banner: same label.
- On the Settlement Run tab header, beside `Examine other pricing server runs →`:
  `↺ Revert to original EOD run`, which only renders while an override is
  staged.

The header placement is the important one — it sits where the operator is
looking when they decide the override was wrong, next to the link that brought
them there.

**Scope:** Revert clears the run substitution only. Per-strike price overrides
made on the Slice Review screen are a separate layer with their own revert
controls ([`user-edit-controls.md` § Revert buttons](user-edit-controls.md#revert-buttons-revert-slice--revert-all)).

## Instances

**What it does:** The instance selector in the global header chooses which
settlement snapshot the tab reads and whether it is writable. Six instances,
each carrying a type (EOD / ITD) and an edit flag.

| Instance | Type | Snapshot anchor | Editable |
|---|---|---|---|
| `OPTEOD-EDIT` | EOD | 2:00:00 PM | Yes |
| `OPTITD-EDIT` | ITD | 10:30:00 AM | Yes |
| `OPTEOD` | EOD | 2:00:00 PM | No |
| `OPT1400` | EOD | 2:00:00 PM | No |
| `OPTITD` | ITD | 10:30:00 AM | No |
| `OPT1030` | ITD | 10:30:00 AM | No |

**Edit instances** enable the run radios, both stage buttons and `Submit
settles`, and carry an amber `EOD · Edit` badge.

**View-only instances** are published snapshots. Runs remain fully inspectable
and the drill-down works normally; every write control is greyed with a
`not-allowed` cursor, and a grey banner names the edit peer to switch to:
*"OPTEOD is a published settlement snapshot — runs can be inspected, but
overrides and submission are disabled. Switch to OPTEOD-EDIT to make changes."*
Read access is never gated — the diagnostic value of the grid doesn't depend on
being able to write.

**Switching instance** re-anchors the time bands to the new snapshot time and
clears the selection, any staged override, the custom range and the paging
position. Nothing carries across a snapshot boundary.

## Historical run drill-down

**What it does:** Clicking a run's timestamp — or any cell in its columns —
opens that run's slice view full-screen: the skew chart, the 23-column strike
table, the validation legend, all in the same format as the live Slice Review
screen ([`main-settlement-table.md`](main-settlement-table.md),
[`skew-graph.md`](skew-graph.md)). Clicking a *cell* opens that cell's series;
clicking a *timestamp* opens the first currently-LDC series, since that's the
one the operator came to look at.

**Read-only.** A brown header bar states which run is being viewed, and a
banner above the chart repeats *"Read-only historical run — no edits allowed."*
No cell is editable, no seed toggle responds, and there is no Recalculate. A
historical run is a record of what the server produced; editing one would create
a state that never existed.

**Navigation inside the drill-down:** `‹` / `›` step through the 12 slices
within the same run, a dropdown jumps directly to one, and `← Back to run grid`
returns to the grid at the scroll position and page it was left at.

**The validation legend renders in full** even though nothing is editable, so the
cell colours carry the same meaning they do on the live screen. Severity,
source resolution and precedence follow
[`validation-and-conditional-formatting.md`](validation-and-conditional-formatting.md)
exactly; the preview-source states simply never occur here, since there are no
pending edits in a historical run.

## Not built / open

- **Auto-default (case 1) has no UI representation.** The 1:59:30 run is
  currently just the leftmost column. It should carry a `Default LDC target`
  marker, and the toolbar should state what happens when nothing is staged.
  Until rule 1 is switched on server-side (see § Sequencing above), the
  distinction between case 1 and case 2 isn't visible to the operator.
- **All-SABR / all-LDC filter buttons** remain greyed per spec and are not built
  out further in this revision.
- **Server-unavailable empty state.** The trading-hours and futures-price
  constraints are currently communicated by a grid footnote and by the absence
  of columns. An explicit "pricing server produced no runs in this window"
  panel would make the case unambiguous; not built pending operator feedback on
  whether the implicit form reads clearly.
- **Audit trail for run overrides.** Staging an override should emit an audit
  entry in the same form as a price override
  ([`audit-and-logging.md`](audit-and-logging.md)) — operator, timestamp,
  snapshot replaced, run substituted. Not yet specified on the wire.

# TOPICS

- options-settlement
- eris-options-settle-ui
- gui
- pricing-server
- ldc-fallback
- overrides
