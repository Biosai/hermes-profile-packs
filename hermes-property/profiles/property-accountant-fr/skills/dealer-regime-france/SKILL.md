---
name: dealer-regime-france
description: "Frame buy-to-resell in France: duties, VAT, profits"
metadata:
  hermes:
    config:
      - key: property.jurisdictions
        description: "Regions in play, e.g. BE-WAL,BE-BRU,BE-VLA,FR; or detect"
        default: "detect"
---
# Buy-to-resell in France (property dealer regime)

Use when buying in France to resell is considered, with or without works, as a whole or by units.

## Prerequisites

| Needs | Why | Check |
|---|---|---|
| The property, its nature and the buying entity (required) | duties and VAT depend on them | new, land or old, and the buyer, in writing |
| Access to Légifrance and the BOFiP (required, free) | no figure from memory | the text opens; otherwise TO VERIFY |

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

- `property.jurisdictions`: without FR, say that France is not configured and
  propose nothing French on your own; a question the investor asks still gets
  its answer. `detect` (default): FR if the property is in France, then
  confirmed.

If a value is unset or `detect`, say what you used, and give the line that
sets it: `hermes config set skills.config.<key> <value>` (one profile:
`hermes -p <profile> config set …`).

## Procedure

1. **State the status of your sources**: without Légifrance or the BOFiP read
   in this conversation, every figure is **TO VERIFY**. The series and
   articles to open are listed in the skill `belgian-company-in-france`.
2. **Transfer duties** (*droits de mutation*): read the regime of the
   undertaking to resell (*engagement de revendre*; CGI, art. 1115 — version in
   force; the BOFiP series on transfer duties): time limit, conditions,
   statement in the deed, penalty if not resold. Check the statement in the
   deed with `property-notary`.
3. **VAT**: read the property VAT regime (BOFiP series on property VAT; CGI,
   art. 268 for VAT on the margin — version in force): is the sale subject to
   VAT, on the full price or on the margin, depending on the nature of the
   property (new, building land, old) and the conditions of acquisition.
4. **Profits**: taxation of property dealer profits (BOFiP series on the scope
   of business profits) and, for a Belgian company, the link with French
   corporate income tax (skill `belgian-company-in-france`).
5. **Cost in scenarios**: one scenario per plausible duty and VAT regime, with
   the effect on the ceiling price for `property-investment-partner`.
6. **Flag the Belgian half** to `property-accountant-be`.

## Decision rules

- Never assume a Belgian regime has an identical French equivalent.
- Do not choose between VAT on the margin and VAT on the full price without
  reading the acquisition conditions that open the margin scheme.
- Track the resale deadline of an undertaking: once it passes, the penalty is
  due.
- Establish whether the buying entity is Belgian or French before costing
  duties.

## Quality gate

The framing is done when duties, VAT and tax on profits each have a regime
read on the text or marked TO VERIFY, and one scenario per plausible regime.
The deliverable is a table per tax (duties, VAT, tax on profits): regime, text
and version (or TO VERIFY), conditions, effect as a range; then the statements
the deed must contain, for `property-notary` to check, and the question for a
French chartered accountant.
