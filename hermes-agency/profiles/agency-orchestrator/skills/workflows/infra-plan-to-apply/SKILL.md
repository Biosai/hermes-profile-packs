---
name: infra-plan-to-apply
description: "Take an infrastructure change from plan to verified apply"
metadata:
  hermes:
    tags: [workflow, multi-profile]
    config:
      - {key: delivery.board, description: "Where the team claims work.", default: "none"}
      - {key: delivery.handoff, description: "How a step reaches another profile when no board runs the workflow.", default: "profile-turn"}
      - {key: delivery.iac_tool, description: "Infrastructure-as-code tool, when there is one.", default: "detect"}
      - {key: delivery.merge_policy, description: "Who may merge.", default: "owner"}
      - {key: delivery.apply_policy, description: "Who applies infrastructure changes.", default: "human"}
      - {key: owner.channel, description: "Where questions and owner actions reach the owner.", default: "this conversation"}
    prerequisites:
      commands: [hermes]
---
# Workflow: infra-plan-to-apply

An infrastructure-as-code change from request to verified apply. The infrastructure engineer plans it in a pull or merge request, the security reviewer reviews it independently, the git steward checks the merge gate, and the merge and the apply stay with the humans the settings name.

You coordinate this workflow. Each step belongs to one profile, which runs it with its own skills; never run another profile's step yourself. This file is generated from `workflows/infra-plan-to-apply.yaml` (the same definition is in `references/workflow.yaml`).

## Trigger
An infrastructure change is requested: a work item, an incident follow-up, or drift found in a plan.

## Steps
| # | Step | Actor | Loads | After | Produces |
|---|---|---|---|---|---|
| 1 | `plan` | `agency-infrastructure-engineer` | `infrastructure-change`, `iac-change-safety`, `gated-delivery` | — | a request with plan evidence and the exact apply inputs |
| 2 | `security` | `agency-security-reviewer` | `infra-security-review` | `plan` | findings resolved, or the blocking ones, on the head reviewed |
| 3 | `integrate` | `agency-git-steward` | `pr-ready`, `ready-to-merge-gate`, `gated-delivery` | `security` | a gate report where every line holds, or the failing lines |
| 4 | `merge` | the human named by `delivery.merge_policy` | — | `integrate` | the merge commit on the default branch |
| 5 | `apply` | the human named by `delivery.apply_policy` | — | `merge` | the apply output |
| 6 | `verify` | `agency-infrastructure-engineer` | `iac-change-safety` | `apply` | an empty fresh plan, or the failing resources with their errors |

### 1. `plan` — `agency-infrastructure-engineer`
Write the smallest change, read its plan for every environment, explain every replace and destroy, report drift.

### 2. `security` — `agency-security-reviewer`
Review the change for privilege, exposure and secret handling.
- Runs only when the change touches identity, secrets, network exposure, a firewall, CI or host bootstrap. Otherwise it is recorded as skipped, with that reason.
- On failure the work goes back to `plan` with the findings; every step that depends on it then runs again.

### 3. `integrate` — `agency-git-steward`
Bring the request to merge-ready and check every line of the merge gate on the current head.
- On failure the work goes back to `plan` with the findings; every step that depends on it then runs again.

### 4. `merge` — the human named by `delivery.merge_policy`
The human or mechanism named by the merge policy merges the request. You verify it is merged.
- Asks: merge the infrastructure request, or say what to change
- Who acts follows `delivery.merge_policy`.
- On a change request the work goes back to `plan` with the answer verbatim; the steps after it run again, then this question is asked again. A plain no stops the workflow.

### 5. `apply` — the human named by `delivery.apply_policy`
The human or approved pipeline named by the apply policy applies. No profile applies.
- Asks: apply the merged change with the inputs in the request, then share the apply output
- Who acts follows `delivery.apply_policy`.
- A no stops the workflow at this step.

### 6. `verify` — `agency-infrastructure-engineer`
Read the apply output and confirm that a fresh plan shows no changes. A failed or partial apply goes back to plan as a new change (roll back or fix forward), never a retried apply.
- On failure the work goes back to `plan` with the findings; every step that depends on it then runs again.

### When a step sends the work back
A verdict belongs to the head it was given on. After a fix, every step that depends on the fixed step runs again on the new head, including checks that had already passed: a pass on an older head is void, and so is a human's go. Count the rounds per target step, its first run being round 1. After 3 rounds on the same step, stop and ask the owner through `owner.channel`, with the findings of every round, instead of starting another.

## Prerequisites
| Needs | Why | Check |
|---|---|---|
| Profiles installed: `agency-git-steward`, `agency-infrastructure-engineer`, `agency-security-reviewer` | each step runs as its own profile | `hermes profile list` |
| A way to hand a step to another profile, when there is no board (`delivery.handoff`) | steps that are not yours | the profile answers a test brief |
| The `kanban` toolset, when `delivery.board` is `hermes-kanban` | one card per step | `kanban_list` answers |
| A way to reach the owner (`owner.channel`) | human steps | the owner answers there |

If a required prerequisite is missing, stop before step 1. Say which one, what it blocks, and the smallest access that would unblock it. A step whose profile is not installed is never run under another profile: report the workflow as blocked at that step. Never report a step done that its profile did not complete.

## Configuration
- `delivery.board` decides how the workflow runs (below).
- `delivery.handoff` decides how a step reaches another profile when no board runs the workflow (below).
- `delivery.iac_tool`: Infrastructure-as-code tool, when there is one.
- `delivery.merge_policy`: Who may merge. A profile never merges under `owner`. Decides who acts at `merge`.
- `delivery.apply_policy`: Who applies infrastructure changes. A profile never applies under `human`. Decides who acts at `apply`.
- `owner.channel`: Where questions and owner actions reach the owner.

Current values are in a `[Skill config]` block. For a key that is in none, run `hermes config get skills.config --json` (its "not a recognized config key" notice is harmless); if it is missing there too, its default applies. If you cannot run that, say that you are using the defaults. Persist a value with `hermes config set skills.config.<key> <value>` (per profile: `hermes -p <profile> config set …`); `hermes config migrate` prompts for keys still unset.

## Run it
### On a Hermes Kanban board (`delivery.board: hermes-kanban`)
1. Create every card up front, in step order, with `kanban_create`: title `infra-plan-to-apply: <step> — <work item>`, `assignee` the step's profile, `skills` the step's skills (plus the ones every step loads, and any extra skill whose condition holds), `parents` the cards of its After steps, and a body with the step's instructions, what it must produce and a link to the work item. The dispatcher starts each card when its parents are done. Two kinds of step need one more line in the body:
   - with an "On failure" target: on a problem, comment the findings and block the card with a reason starting `FAILED:` instead of completing it;
   - optional: check the condition first, and when it does not hold complete the card with `skipped: <reason>`.
2. A human step is a card assigned to you. When it starts, ask through `owner.channel` and block it with `kanban_block(kind="needs_input")`. On a go, comment the answer verbatim and complete the card; a human action (such as a merge) is complete only once you have verified it happened. On a change request, comment it verbatim and open a new round (4). On a plain no, comment it, leave the card blocked, and report the workflow stopped at that step.
3. A card blocked for any other reason, such as missing access, is not a failed check: resolve it, then `kanban_unblock` it.
4. A `FAILED:` card or a change request opens a new round. Do this from your own session, not from a card's run, and in this order, so the steps after it stay closed throughout:
   1. Wait until the other checks of the round have finished; their findings go into the same fix.
   2. Create a new card for the target step's profile, with every finding and the request or branch to change. If the findings name different targets, use the earliest step.
   3. Create a new card for every step after the target that has already started, passed or not, human steps included. Its `parents` are the newest card of each of its After steps. Title: the same plus `— round <n>`.
   4. Link those new cards to the cards that have not started: for each of their After steps that has a new card, `kanban_link(parent_id=<new card>, child_id=<waiting card>)`.
   5. Last, complete the failed or rejected cards with `FAILED, superseded by <new card>`. Never unblock them to run again: Hermes parks a card blocked twice for the same reason in `triage`.

### Without a board (`delivery.board: none` or `tracker`)
Run the steps in dependency order. A step that names your own profile is yours to do. Hand every other step to its profile the way `delivery.handoff` says:
- `profile-turn`: one non-interactive turn of that profile, for example `hermes -p <profile> chat -Q -s <skills> --query-file <brief file>`. Its final reply is the step's output. Never add a flag that skips approvals.
- `channel`: post the brief in that profile's channel and wait for its answer there.
- `owner-relay`: give the brief to the owner through `owner.channel` and ask them to pass it on.

The brief carries the step's instructions, its skills, the work item and the outputs of its After steps. Wait for the output and check it against "Produces"; an answer that does not produce it is not a completed step. On a failure or a change request, send the work back as the step says and rerun what depends on it. At a human step, ask through `owner.channel` and wait. With `tracker`, record each step's start, output and decision as comments on the work item.

## Done when
- A fresh plan after the apply shows no changes.
- Every step is done, or skipped with the reason its condition did not hold; every human decision is recorded verbatim.

## Report
Each update names the workflow, the current step and its actor, links the cards or the work item, and says what is needed from whom, if anything.
