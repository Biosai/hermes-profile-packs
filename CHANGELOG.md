# Changelog

All notable changes to Hermes Profile Packs will be documented here.

## Unreleased

### Game development capabilities

- Recovered PR #39 onto `main`: equipped `agency-fullstack-engineer` with `openapi-spec-generation`, `playwright-cli`, `supabase-postgres-best-practices`, reused `accessibility` and `rest-graphql-debug`, local CLI references, and disabled Context7/Sentry MCP opt-ins. Excluded superseded commit `c543c36` (superseded by PR #49).

- Recovered PR #38 onto `main`: added six reviewed Three.js skills across ten Agency profiles for code-authored browser games (scene setup, procedural geometry, lighting, performance, gameplay systems, and UI).

- Recovered PR #37 onto `main`: added 12 reviewed game-production skills and local tool workflows to 17 Agency profiles, plus disabled, role-specific Godot MCP templates with a pinned source build and patch removing generic runtime evaluation. See `docs/AGENCY_GAME_DEVELOPMENT.md`.

### Pack registry

- `install.py` and `scripts/update_readme_counts.py` read the packs from `packs.json` instead of a fixed list of three. A pack may carry its own `display_name` and recommendation `hints` there. Nothing changes for Agency, Council and Academy.

### Reference-guided game development

- Bundled the complete MIT-licensed `reference-to-game` toolkit and attribution in six specialist Agency profiles (Game Designer, Godot Engineer, Fullstack Engineer, Level Designer, Technical Artist, Art Director). Kept it on demand with no new automatic provider, paid-generation, or profile permission grants; retained the existing distribution identities and used the reviewed on-demand capability materializer.

### Reviewed installed-profile content updates

- Added an optional, read-only-first source sync for individually approved SOUL and skill packages, with exact-file-hash approval, private atomic backups and guarded rollback. The command preserves user-added skills and leaves installed configuration, manifests, runtime state and profile versions untouched. Unlike native `hermes profile update`, it never bulk-overwrites locally different content.


### Native profile personalities

- Authored individually differentiated native `/personality` defaults for all 167 public Profile Packs distributions (114 Agency, 30 Academy, 22 Council, Hermes Wear). Each retains its SOUL, existing skills, model/provider freedom, reviewed disabled integrations and restricted execution controls.
- Made curated personality sources and deterministic configuration materialization part of the authoring standard, including updates to BotFather and regression coverage. Existing installed profiles preserve their local `config.yaml` unless a user explicitly approves a scoped migration.
- Completed two matched, bounded Parenting Coach live model comparisons (four successful native executions): confirmed actual overlay delivery and modest improvements in focus/precision. No blanket behavioral certification or automatic installation is claimed.

### Changed (fork)

- **Skills now say where their current settings are.** Hermes shows the values when a skill is started as a command, preloaded or run from cron, but not when the agent opens it itself: a value set by the team was then silently ignored. The 81 skills that declare settings and the rendered workflows tell the agent to look them up, and to say so when it cannot. `scripts/check_skill_shape.py` requires the sentence.
- **Workflows on a Hermes Kanban board: a failed check now opens a new round of cards.** The earlier instructions reused the failed card. The merge gate could start before the other checks had run again on the new head, and a second failure of the same check sent its card to `triage`. `scripts/verify_workflows_on_kanban.py` runs every definition through failed checks, dependency invalidation and human change requests on a real, temporary board.
- **Prerequisites are optional.** An added skill has `## Prerequisites` only when it needs access or tools, `## Configuration` only when it reads settings, and may leave out `## Decision rules`.
- **Hermes Property, corrected against the primary texts it cites.** Co-ownership charges on a sale: the incoming owner bears the listed debts unless the parties agree otherwise, with three points that allow no contrary clause (new `co-ownership-file/references/charges-on-sale.md`; Belgian Code civil, art. 3.94). Judicial public sales are a single session with no overbid (Code judiciaire, art. 1587 and 1193). The base of acquisition costs in a mixed purchase-and-option structure is no longer asserted without a source: both are computed until the notary confirms one. Short-term letting income is researched as a range before the owner is asked.
- **Lessons from use, added to the references of skills this fork owns:** network choice and set-day fees when leaving an exchange, whose an existing exchange account is, address poisoning, pricing by token identity, an entry is booked only once its commit is on the default branch, exact-match exclusion of internal accounts and unregistered event parameters, declined and stale drafts, search guards that tell "no match" from "search failed", dated open-water swims, and "send as" addresses relayed through another provider.

### Added (fork)

- Distilled three Hermes teams running in production into public, generalized content, adding to upstream profiles wherever one already owned the job:
  - **Role-owned skills on existing Agency and Council profiles**, each in the profile whose role owns the job and in the same shape as its neighbours (Use when, Procedure, Decision rules, Quality gate, at most 650 words, detail in `references/`). Examples: `go-backend-craft` (backend engineer), `real-run-verification` and `test-design-maxims` (QA), `ready-to-merge-gate` (git steward, building on `pr-ready`), `migration-verification` (database engineer), `iac-change-safety` (infrastructure), `infra-security-review` (security reviewer), `approval-gated-publishing` (social and email), `double-entry-books` (finance ops and the Council finance coach), `endurance-race-plan` (Council fitness coach). No baselined file is edited.
  - **Hermes Property** (`property-*`), a new pack: an expert panel for a property investor in Belgium and France. Its eight profiles have the six-section SOUL of the other packs; the panel's shared rules are the shared skill `panel-rules`, which every profile ships and preloads. Written in English; profiles reply in the investor's language.
  - **`agency-onchain-engineer`**, a smart-contract specialist: no upstream profile owned contracts and their deployments.
  - Recipes `gated-repo-delivery`, `solo-founder-portfolio` and `property-deal-review`.
- **Portable settings** (`docs/PORTABLE_SKILLS.md`): what differs between teams (code host, repository layout, issue tracker, board, merge and apply policy, analytics and payments sources, books format, how the owner is reached) is a Hermes setting from one shared registry, declared in each skill's frontmatter. Each added skill lists its prerequisites and stops cleanly when access is missing. `scripts/check_skill_shape.py` enforces the shape and the registry and runs in `validate.py`.
- **Workflows, separate from skills** (`docs/WORKFLOWS.md`): the runnable form of a recipe's step list, with the same owners.
  - Seven are defined in `workflows/*.yaml` and rendered by `scripts/sync_workflows.py`, which checks every step's profile and skills, dependencies, human deciders and settings. A workflow of two or more profiles is coordinated by the pack's orchestrator. `issue-to-merge` is the `software-delivery` recipe step for step, and that recipe now names it.
  - A failed check or a human's change request sends the work back; every dependent step then reruns on the new head, and the number of rounds is bounded (`max_fix_rounds`, `on_reject`).
  - Twelve more are run by one profile and live under `skills/workflows/`.
  - On a Hermes Kanban board a workflow runs as one card per step, and the card assigned to a profile is its claim. Without a board, `delivery.handoff` says how a step reaches another profile.
  - A team with fewer profiles than a workflow has roles renders its own copy (`--render <name> --solo`, or `--assign ROLE=WHO`). When one profile holds every role, the rendering says that no second profile checks the work.
- **Multi-wallet crypto finance** for `agency-finance-ops` and `council-finance-coach`, beside `double-entry-books`: `wallet-registry` (whose each wallet and exchange account is, and why; no keys, addresses shortened), `evm-wallet-audit` (read-only multichain inventory, spam rules, sources that failed named) and `crypto-exchange-exit` (leaving an exchange, receiving wallet of the same owner, dated venue and on-ramp checks). New setting `wallets.registry`. The profile plans; the owner signs and moves funds.
- Skills shipped by several profiles have one canonical source in `shared-skills/`; `scripts/sync_shared_skills.py` writes the copies and validation holds them byte-identical.
- The root installer and README count generator read packs from `packs.json` instead of a fixed list of three; a pack may declare its own `display_name` and recommendation `hints` there.
- Merged upstream through #47 (Pixel Artist, native personalities, personality migration, reviewed profile sync). The nine profiles this fork adds (`agency-onchain-engineer` and the eight `property-*`) have curated personalities in the upstream template; Hermes Property moves to 0.2.0 as its profiles now ship a `config.yaml`. `scripts/check_skill_shape.py` lists upstream skills added after `capabilities/baseline.json` was frozen (`UPSTREAM_AFTER_BASELINE`), so only this fork's skills are held to its shape.
- Merged upstream through #49 (profile evaluation workbench, AI & Agent Instructor, `reference-to-game`, simpler Agency delivery policies). `agency-onchain-engineer` follows the new Agency SOUL: no Collaboration section, the shorter working standard and definition of done, and one added line saying that an authorization to deploy directly covers testnets only. Hermes Property keeps its six-section SOUL. The evaluation runner reads its packs from `packs.json`, so `property-*` profiles can be evaluated too. `UPSTREAM_AFTER_BASELINE` gains the six AI & Agent Instructor skills. README counts regenerated: 176 profiles, 177 with Wear.
- Merged upstream through #55 (pack registry, game-development and Three.js skills, full-stack tooling, skill security check). `install.py` now differs from upstream only by the `workflows` a recipe reports.

### Profile quality

- Clarified Council interaction modes so listening and direct answers can complete a conversation without mandatory files, actions or ending questions. Corrected assumed user biography, stale collaborator references and malformed SOUL Markdown.
- Made Council handoffs and optional continuity conditional on available, authorized native capabilities and minimum necessary personal context.
- Added domain-specific Academy human teaching kits, with diagnostics, differentiated misconceptions, worked reasoning, graduated hints and changed transfer tasks linked from existing skills. Preserved the separate Continuing Education contract.
- Added profile/skill review coverage, synthetic behavioral cases, a source-to-catalog mapping and explicit acceptance records. Live verification status is documented separately from source content changes.

### Added

- Added Agency Pixel Artist with editable sprite, frame-animation, tileset and export workflows, two reviewed Hermes Hub skills, and disabled Pixelorama and Aseprite integrations. The pinned bridge builds retain normal editor tools and separate raw script execution from the shipped integrations.

- Completed coordinated capability selection across all 166 public distributions: 24 pinned skill trees across 241 targeted assignments, an on-demand guide for every profile, six optional plugin declarations and 13 disabled MCP templates. Included full skill support trees, provenance, licenses, egress/setup disclosures, native seeding compatibility and offline materialization checks; preserved original role-owned source and restrictions.
- Added complete machine-readable/readable matrices, a source preservation baseline, native install/seeding/discovery/update proof, least-privilege MCP allowlists, explicit credential/upload/billing gates and documented unsupported-candidate exclusions. Ordinary profile installation activates no external integration.

- Added Hermes Wear device-awareness protocol, three on-demand device interpretation skills, and synthetic contract fixtures. Live watch/device tool integration remains separate and is not claimed complete.

- Expanded standalone `hermes-wear` to v1.1.0 with ten wrist-specific skills, voice transcript repair, quick capture, time/reminder safeguards, integration-backed confirmation, background run/reconnect recovery, private memory rules, watch safety, and explicit skills/read-only web toolsets while preserving the restricted execution boundary.
- Added `council-vehicle-steward` with four original, evidence-first skills for vehicle records, manual-linked maintenance, repair/recall questions, and ownership planning, preserving source uncertainty, privacy, and user approval for consequential actions.
- Added `agency-hermes-config-manager`, a conversational control-point specialist for safely inventorying, selecting, previewing, applying, verifying, and rolling back Hermes configuration across individual profiles or approved groups. It supports model/provider assignment and secure Hermes credential setup while requiring exact target approval, supported CLI interfaces, secret-safe handling, per-profile readback, active-profile protection, and explicit runtime-operator handoffs. Its procedures are original to this repository and grounded in verified Hermes CLI behavior.
- Added `agency-reverse-engineer`, an engineering specialist for authorized software-artifact triage, static and contained dynamic analysis, and protocol or format reconstruction. The profile produces evidence-backed reports, specifications, and reproducible validation artifacts while preserving explicit authorization, containment, non-exploitation, and adjacent security/implementation boundaries. Its procedures are original to this repository and do not vendor third-party material.
- Added `agency-botfather`, a portable profile-pack authoring specialist that sharpens approved role contracts, authors focused SOUL and skill artifacts, updates routing/roster documentation, preserves pinned third-party provenance, and validates distributions before independent review. Its `profile-pack-authoring` procedure adapts selected MIT-licensed methods from `techjanitor/botmaker` revision `93eb3b6d3976b115a372598fa5c02c4f6ab63ed2` while excluding live-profile mutation, runtime state, model/provider pins, safeguard overrides, and recursive profile factories.
- Added Hermes Academy Continuing Education with canonical learner and instructor skills, Dean routing, native Bot Chat and `message_agent` teaching, native goal and `/learn` integration, minimum-sufficient instruction, transfer assessment, and learner-skill preservation. Participating Agency profiles preload `academy-continuing-education`; faculty preload `teach-profile`; and the Dean preloads `faculty-routing`.
- Hardened Dean routing with manifest-owned category fallbacks, same-category interdisciplinary fallback only, fail-closed cross-category behavior, installed-profile-aware selection, exact-word and tie-safe role fallback, and a self-contained installed routing contract. Academy validation keeps manifest and Dean routing policy synchronized.
- Documented the required Hermes capabilities and the current standard-release compatibility limitation for Continuing Education.
- Added `docs/CONTINUING_EDUCATION.md` as the current behavior/status guide and updated the normative architecture contract with the selected transport and learner-skill preservation invariant.
- Integrated Team Recipes into the canonical root `install.py` wizard and agent/script interface, including direct recipe browsing, `--list-recipes`, `--recipe`, and `--tier` selection.
- Added confidence-aware recipe promotion: a recipe must clear both a minimum score and a minimum lead over alternatives before the installer presents it as a clear match; ambiguous goals fall back to individual profiles.
- Added additive `recipe_match` and `recipe_recommendations` fields to `--recommend --json` while preserving the existing individual-profile `recommendations` contract.
- Added shared `recipe_catalog.py` so `install.py` and the focused `recipes.py` client use one recipe registry/scoring/confidence implementation.
- Added exact root-installer recipe dry-run coverage and compatibility tests.
- Added a validated `recipes.json` team-composition layer with minimal, recommended, and expanded tiers across Agency, Council, and Academy.
- Added `recipes.py` for deterministic recipe discovery, recommendation, dry-run planning, JSON output, and explicit `--yes` installation through the existing profile installer.
- Added first-team onboarding, team operating guidance, post-install verification, troubleshooting, and sanitized worked examples.
- Added `coordination-pattern-selection` to Agency Orchestrator and strengthened its SOUL to prefer the smallest capable team instead of delegation-by-default.
- Added recipe schema validation and root recipe tests for tier monotonicity, profile resolution, recommendation behavior, and JSON dry-run plans.
- Documented the source/runtime boundary for recipes and optional routines.
- Added an interactive root installer wizard that recommends a small profile set from plain-language goals, supports pack/category browsing and direct search, previews the exact install plan, and still offers an explicit install-everything path.
- Added a deterministic agent/script interface with JSON catalog and recommendation output, exact profile/category selection, pack filtering, dry-run planning, and non-interactive `--yes` installation.
- Added profile-selection payload estimates so sparse installs show how much of the catalog they avoid installing.
- Added root installer tests and CI coverage while preserving the existing pack-first installer commands.

## 0.4.0 - 2026-08-22

### Added

- Expanded **Hermes Academy** from 15 to 30 faculty profiles and from 60 to 120 purpose-built teaching skills.
- Added dedicated faculty for physics, chemistry, biology, statistics, data science, philosophy, law and legal studies, theology and religious studies, education and pedagogy, cybersecurity, cloud and systems, project management, automotive, culinary arts, and music.
- Added explicit specialist routing so clearly specialized requests prefer the dedicated faculty member while preserving `academy-natural-sciences-professor` as the interdisciplinary natural-sciences chair.
- Added Academy v0.2 tests that enforce the 30-profile / 120-skill release target, second-wave faculty presence, broad-chair preservation, and valid specialist routing.

## 0.3.0 - 2026-08-22

### Added

- Added **Hermes Academy**, a new `academy-*` profile pack for academic, technical, vocational, and professional teaching.
- Added an initial 15-profile faculty led by `academy-dean`, with 60 purpose-built teaching skills.
- Added professors for mathematics, writing and rhetoric, natural sciences, computer science, engineering, history, social sciences, economics, business, research methods, and health sciences.
- Added instructors for languages, skilled trades, and arts/design.
- Added the Academy teaching contract, installer, validator, tests, documentation, root routing, and CI coverage.

## 0.2.0 - 2026-08-22

### Added

- Expanded Hermes Council from 11 to 21 profiles and from 44 to 84 purpose-built skills.
- Added `council-health-navigator` for healthcare preparation, neutral health logging, preventive-care organization, and follow-up.
- Added `council-resilience-coach` for non-clinical stress regulation, recovery, and healthy coping.
- Added `council-time-attention-coach` for realistic planning, focus, attention management, and calendar boundaries.
- Added `council-career-coach` for career direction, opportunity evaluation, job-search strategy, and work boundaries.
- Added `council-personal-admin-steward` for documents, forms, renewals, appointments, accounts, and subscriptions.
- Added `council-preparedness-steward` for household emergency planning, go-bags, contact plans, and contingencies.
- Added `council-recreation-guide` for hobbies, restorative leisure, play, outings, and low-pressure novelty.
- Added `council-travel-planner` for current, practical trip planning, itineraries, packing, and budgets.
- Added `council-communication-coach` for assertiveness, listening, repair, conversation rehearsal, and message clarity.
- Added `council-community-coach` for friendship, belonging, support networks, and community participation.
- Expanded Council documentation with clearer safety, authority, and specialist-boundary guidance.

## 0.1.0 - 2026-08-22

### Added

- Initial public monorepo structure for reusable Hermes profile packs.
- Imported Hermes Agency with 109 professional profiles from the existing standalone profile-pack repository.
- Added Hermes Council with 11 personal-life profiles and 44 purpose-built skills.
- Added `council-steward` as the Council coordinator and minimum-context routing owner.
- Preserved the authored `council-life-coach` and `council-fitness-coach` SOUL definitions while converting them into portable profile distributions.
- Added repository-wide installation, validation, portability checks, CI, contribution guidance, security policy, and pack specification.
## AI & Agent Instructor

- Added `academy-ai-agent-instructor`, five focused teaching skills, and an optional bounded read-only study-source MCP.
- Added Academy specialist routing and updated capability/count catalogues for the new profile.
- Kept private learner state and Study Room transport outside the portable distribution.
