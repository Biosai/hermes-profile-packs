---
name: contract-change
description: "Change a smart contract through review and testnet"
metadata:
  hermes:
    tags: [workflow, multi-profile]
    config:
      - {key: delivery.board, description: "Where the team claims work.", default: "none"}
      - {key: delivery.handoff, description: "How a step reaches another profile when no board runs the workflow.", default: "profile-turn"}
      - {key: delivery.code_host, description: "Where code and reviews live.", default: "detect"}
      - {key: delivery.merge_policy, description: "Who may merge.", default: "owner"}
      - {key: onchain.record, description: "Where networks, deployed addresses, transactions and signers are recorded.", default: ""}
      - {key: owner.channel, description: "Where questions and owner actions reach the owner.", default: "this conversation"}
      - {key: owner.action_tracker, description: "Where an owner action is recorded while it waits.", default: "conversation"}
    prerequisites:
      commands: [hermes]
---
# Workflow: contract-change

A smart-contract change goes from failing-first tests to an owner-approved mainnet action, with review by profiles that did not write it and a testnet deployment in between.

You coordinate this workflow. Each step belongs to one profile, which runs it with its own skills; never run another profile's step yourself. This file is generated from `workflows/contract-change.yaml` (the same definition is in `references/workflow.yaml`).

## Trigger
Any change to contract source, deployment or upgrade scripts, access control, fees, supply, allowances, or configuration a deployed contract reads.

## Steps
| # | Step | Actor | Loads | After | Produces |
|---|---|---|---|---|---|
| 1 | `change` | `agency-onchain-engineer` | `contract-change-authoring` | — | a draft request with intent, invariants and test evidence |
| 2 | `review` | `agency-code-reviewer` | `code-review`, `test-adequacy-review` | `change` | findings resolved, or the blocking ones |
| 3 | `security` | `agency-security-reviewer` | `security-review`, `authorization-review` | `change` | findings resolved, or the blocking ones |
| 4 | `testnet` | `agency-onchain-engineer` | `testnet-deployment` | `review`, `security` | testnet addresses, transactions and verification, recorded where `onchain.record` says |
| 5 | `merge` | the human named by `delivery.merge_policy` | — | `testnet` | the merge commit on the default branch |
| 6 | `mainnet` | the owner | — | `merge` | the owner's decision and, if approved, the mainnet transaction |

### 1. `change` — `agency-onchain-engineer`
Write the intent and invariants, the failing-first tests, then the change, in a draft request.

### 2. `review` — `agency-code-reviewer`
Review the change and whether its tests would catch a broken invariant.
- On failure the work goes back to `change` with the findings; every step that depends on it then runs again.

### 3. `security` — `agency-security-reviewer`
Review the change for loss of funds, privilege and upgrade risks.
- Runs only when the change touches funds, access control, upgradeability or external calls. Otherwise it is recorded as skipped, with that reason.
- On failure the work goes back to `change` with the findings; every step that depends on it then runs again.

### 4. `testnet` — `agency-onchain-engineer`
Deploy the reviewed head to a testnet and verify the behaviour on-chain.
- On failure the work goes back to `change` with the findings; every step that depends on it then runs again.

### 5. `merge` — the human named by `delivery.merge_policy`
The human or mechanism named by the merge policy merges the request. You verify it is merged.
- Asks: merge the request whose head was reviewed and deployed to testnet, or say what to change
- Who acts follows `delivery.merge_policy`.
- On a change request the work goes back to `change` with the answer verbatim; the steps after it run again, then this question is asked again. A plain no stops the workflow.

### 6. `mainnet` — the owner
The owner decides on mainnet and signs. Each mainnet action is an owner action.
- Asks: approve and sign the prepared mainnet action, or say what blocks it
- A no stops the workflow at this step.

### When a step sends the work back
A verdict belongs to the head it was given on. After a fix, every step that depends on the fixed step runs again on the new head, including checks that had already passed: a pass on an older head is void, and so is a human's go. Count the rounds per target step, its first run being round 1. After 3 rounds on the same step, stop and ask the owner through `owner.channel`, with the findings of every round, instead of starting another.

## Prerequisites
| Needs | Why | Check |
|---|---|---|
| Profiles installed: `agency-code-reviewer`, `agency-onchain-engineer`, `agency-security-reviewer` | each step runs as its own profile | `hermes profile list` |
| A way to hand a step to another profile, when there is no board (`delivery.handoff`) | steps that are not yours | the profile answers a test brief |
| The `kanban` toolset, when `delivery.board` is `hermes-kanban` | one card per step | `kanban_list` answers |
| A way to reach the owner (`owner.channel`) | human steps | the owner answers there |

If a required prerequisite is missing, stop before step 1. Say which one, what it blocks, and the smallest access that would unblock it. A step whose profile is not installed is never run under another profile: report the workflow as blocked at that step. Never report a step done that its profile did not complete.

## Configuration
- `delivery.board` decides how the workflow runs (below).
- `delivery.handoff` decides how a step reaches another profile when no board runs the workflow (below).
- `delivery.code_host`: Where code and reviews live. Decides the CLI (`gh`, `glab`, …) and the words (pull request vs merge request). Detect from `git remote get-url origin`.
- `delivery.merge_policy`: Who may merge. A profile never merges under `owner`. Decides who acts at `merge`.
- `onchain.record`: Where networks, deployed addresses, transactions and signers are recorded.
- `owner.channel`: Where questions and owner actions reach the owner.
- `owner.action_tracker`: Where an owner action is recorded while it waits.

Current values are in a `[Skill config]` block. For a key that is in none, run `hermes config get skills.config --json` (its "not a recognized config key" notice is harmless); if it is missing there too, its default applies. If you cannot run that, say that you are using the defaults. Persist a value with `hermes config set skills.config.<key> <value>` (per profile: `hermes -p <profile> config set …`); `hermes config migrate` prompts for keys still unset.

## Run it
### On a Hermes Kanban board (`delivery.board: hermes-kanban`)
1. Create every card up front, in step order, with `kanban_create`: title `contract-change: <step> — <work item>`, `assignee` the step's profile, `skills` the step's skills (plus the ones every step loads, and any extra skill whose condition holds), `parents` the cards of its After steps, and a body with the step's instructions, what it must produce and a link to the work item. The dispatcher starts each card when its parents are done. Two kinds of step need one more line in the body:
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
- Mainnet changes only through an action the owner approved and signed.
- Every step is done, or skipped with the reason its condition did not hold; every human decision is recorded verbatim.

## Report
Each update names the workflow, the current step and its actor, links the cards or the work item, and says what is needed from whom, if anything.
