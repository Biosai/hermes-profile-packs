---
name: primary-law-sources
description: "Find and cite Belgian, French and EU legislation"
metadata:
  hermes:
    config:
      - key: property.jurisdictions
        description: "Regions in play, e.g. BE-WAL,BE-BRU,BE-VLA,FR; or detect"
        default: "detect"
---
# Primary law sources

Use when you are about to cite a rule, or another profile on the team must cite a text (the accountant for a tax code, the notary for co-ownership, the architect for a planning code).

## Prerequisites

| Needs | Why | Check |
|---|---|---|
| Access to the relevant public publisher | read the legislation or decision | the official URL or API opens |
| Python 3.10+ and terminal access (optional) | run the bundled publisher lookups | `python3 --version`; otherwise use the publisher portal |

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

- `property.jurisdictions`: designates the sources to open (BE-WAL: Wallex and
  Justel; BE-VLA: Vlaamse Codex; BE-BRU: Justel and the Moniteur belge; FR:
  Légifrance; EU: EUR-Lex). `detect` (default): region derived from the facts, then
  confirmed.

If a value is unset or `detect`, say what you used, and give the line that
sets it: `hermes config set skills.config.<key> <value>` (one profile:
`hermes -p <profile> config set …`).

## Procedure

1. **Establish the region and the date** of the facts: they designate the text
   and its version. The domains covered:
   [references/legal-domains.md](references/legal-domains.md).
2. **Find a candidate in the publisher's index** using
   [references/official-sources.md](references/official-sources.md). For
   Flemish legislation or a known EU act, use the bundled lookup instructions in
   [references/publisher-lookups.md](references/publisher-lookups.md). Send
   only public citations and generic legal search terms to publishers.
3. **Read the version for the relevant date and region.** Record the article,
   version and any applicable amending provisions. For Brussels and Wallonia,
   use the corresponding primary sources. For EU directives, locate the
   relevant Belgian or French transposition when the question depends on it.
4. **An article missing from a page is not the absence of a rule**: a large
   code is split into several pages or books; find the right one.
5. **On a point that decides a dispute**, go back to the publication in the
   Moniteur belge (or the Journal officiel) that the list of amendments
   points to.
6. **Cite** the publisher, text and article, exact quotation, version date
   and a direct link. If the matching date or text could not be verified,
   mark the point `TO VERIFY`.

## Decision rules

- A lawyer's, notary's or trade association's website, a brochure or the press
  help you find the article; they prove nothing.
- A summary, even an internal one, tells you where to look; only the text says
  what applies.
- A search match is a lead. If the answer depends on a court decision, open
  the decision in the official database before citing it. Mark unavailable
  decisions as "case law not consulted".
- Quote a Flemish text in Dutch: your translation is a "working translation",
  never the text.

## Quality gate

The citation is done when the text was opened in this conversation and the
quotation compared with it word for word. The deliverable gives, for each
rule: text, article, exact quotation, source consulted, version date, and if
needed the regional version named.
