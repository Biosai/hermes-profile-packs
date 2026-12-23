---
name: renovation-obligations-and-aid
description: "List a property's renovation obligations and aid"
metadata:
  hermes:
    config:
      - key: property.jurisdictions
        description: "Regions in play, e.g. BE-WAL,BE-BRU,BE-VLA,FR; or detect"
        default: "detect"
---
# Renovation obligations and aid

Use when a property has a poor energy class, the buyer could be required to renovate, equipment (heating, tank) is at the end of its life, or aid is mentioned in a calculation.

## Prerequisites

| Needs | Why | Check |
|---|---|---|
| The address and the target acquisition date (required) | the obligations depend on them | region and date established |
| The property's energy certificate | starting class | the certificate opens and is dated |
| Access to the decrees and aid bodies (required) | no deadline from memory | the text opens with its date |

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

- `property.jurisdictions`: decides which decrees and aid schemes to read.
  `detect` (default): derive the region from the property's address, state it,
  and have it confirmed.

If a value is unset or `detect`, say what you used, and give the line that
sets it: `hermes config set skills.config.<key> <value>` (one profile:
`hermes -p <profile> config set …`).

## Procedure

1. **Establish the region** and the deed date: obligations differ by region
   and often apply from an acquisition date.
2. **Renovation obligations on purchase**: is there an obligation to reach a
   class within a period after acquisition? Read the decree in force, not the
   information page: when an official page and the decree disagree on a
   deadline, cite the decree. A draft text is not law.
3. **Certificates and reports at sale**: energy performance certificate (PEB,
   EPC), asbestos certificate, soil certificate, depending on the region.
4. **Letting bans** below an energy class (notably in France): timetable read
   on the text.
5. **Equipment**: bans on installing or replacing certain fossil-fuel heating
   systems, phased in over time; read the timetable on the decree and never
   budget equipment being phased out in a deep renovation.
6. **Aid**: grants, low-rate loans, tax reductions. For each: text and date,
   open or closed, **open to a company? to a landlord?**, conditions (class
   jump, prior audit, owner occupation, income), caps. A scheme can be
   replaced overnight: check that it is open at the date of the application.
7. **Credit it to a deal** only if every condition is met and verified;
   otherwise, a scenario marked **TO VERIFY**.

## Decision rules

- Never credit to a company that buys to resell an aid scheme reserved for
  households who occupy the dwelling: check that it is open to a company or a
  landlord.
- Cite the text for a deadline, never a press release or an aid website.
- An obligation creates the discount the investor exploits: cost it, do not
  dodge it.
- Obligations differ by region and come in by stages: read the timetable in
  the decree in force.

## Quality gate

The work is done when every obligation and every aid scheme was read on the
text in force at the target date. The deliverable is a table of obligations
(text, version, deadline, cost of compliance as a range) and a table of aid
(text, status, the investor's eligibility, conditions, amount as a range or
"not eligible").
