---
name: cost-library
description: "Keep the work-item cost library and its dated prices"
metadata:
  hermes:
    config:
      - key: property.cost_library
        description: "Path to the work-item cost library, or none"
        default: "none"
      - key: property.investor_file
        description: "Where the investor file lives: memory or a path"
        default: "memory"
      - key: property.jurisdictions
        description: "Regions in play, e.g. BE-WAL,BE-BRU,BE-VLA,FR; or detect"
        default: "detect"
---
# Cost library

Use when an estimate item has no line, a price is more than a few months old, the investor gives an actual job cost or a cost price, or a scheduled task carries a periodic review.

## Prerequisites

| Needs | Why | Check |
|---|---|---|
| A location for the library (required to keep it) | a line must outlive the session | `property.cost_library` names a readable, writable path |
| Captured, sourced and dated prices (required) | an undated line is not used | every price has its source |

If a required prerequisite is missing, stop before step 1. Say which one, what
it blocks, and the smallest access that would unblock it (read-only first). Do
the parts that do not need it only if they still make sense alone. Never
replace data you could not read with an estimate, and never report "nothing
found" when the lookup failed.

## Configuration

Current values are in a `[Skill config]` block. For a key that is in none, run
`hermes config get skills.config --json` (its "not a recognized config key"
notice is harmless); if it is missing there too, its default applies. If you
cannot run that, say that you are using the defaults.

- `property.cost_library`: a path → the library to read and update; `none`
  (default) → there is none: offer to start one at a path the investor
  chooses; until then, lines stay in the answer, marked "not kept".
- `property.investor_file`: the investor's hourly cost and cost prices, if the
  investor does the works.
- `property.jurisdictions`: the re-indexation index (in Belgium, the ABEX
  index; in France, the published building indices). `detect` (default):
  country of the jobs.

If a value is unset or `detect`, say what you used, and give the line that
sets it: `hermes config set skills.config.<key> <value>` (one profile:
`hermes -p <profile> config set …`).

## Procedure

1. **One line per work item**, with a clear unit (m², linear meter, piece,
   lump sum): description, composition (materials and quantities per unit),
   labor time per unit, sources.
2. **Materials**: supplier price captured, with source and date; price
   excluding VAT; waste and offcuts as a separate percentage.
3. **Labor**: labor time × hourly cost. If the investor file gives the
   investor's real hourly cost, that is their cost price; otherwise a
   contractor's hourly cost, marked as an estimate.
4. **Indexation**: every price carries its date; re-index it on a public
   construction cost index (in Belgium, the ABEX index), stating the index
   and the date used.
5. **Actual job**: when the investor gives an actual cost (invoice, final
   account), record it with its source; it overrides the line it covers and
   serves to recalibrate the line.
6. **Status of each line**: "actual job", "cost price from the investor file",
   "library, indicative".
7. **Check**: a line without a source or a date is not used for estimates
   until it is completed.

## Decision rules

- Never copy an average price found online: it is a seller's price, not a
  work-item line.
- Never mix excluding-VAT and including-VAT prices in the same line.
- Re-index a line before it ages: a figure without a capture date is a
  potentially wrong figure.
- Do not ask the investor for actual jobs: they improve the base, they do not
  condition it.

## Quality gate

The work is done when every line used for an estimate has a source, a date, an
index and a status. The deliverable is the complete work-item line
(composition, time, dated price, index, status), or the list of lines to
refresh, with their age.
