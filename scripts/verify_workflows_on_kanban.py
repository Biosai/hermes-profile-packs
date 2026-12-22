#!/usr/bin/env python3
"""Run every multi-profile workflow on a real Hermes Kanban board, without a model.

The board, its dependency gating and the `kanban_*` tools are Hermes' own. What is
scripted is the behaviour of the profiles: workers pass or fail their card, the human
approves or asks for a change, and the coordinator follows "On a Hermes Kanban board"
as rendered by sync_workflows.py. So this proves the procedure, not that a model
follows it.

For each workflow: every check fails once, parallel checks fail together, a check fails
while its siblings still run, a check never passes, and a human asks for a change. In
each run:

- a step only starts when everything it builds on passed, on the current round;
- a step sent back stops after `max_fix_rounds` rounds, and nothing after it starts;
- no card ends in `triage`, where Hermes parks a card blocked twice for one reason.

    <hermes>/venv/bin/python scripts/verify_workflows_on_kanban.py --hermes-source <hermes>

Only a new temporary directory is used: no account, provider, gateway or existing board.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing
import os
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FIX_ROUNDS = 3          # same default as sync_workflows.py


class Violation(Exception):
    pass


class Run:
    """One workflow on one fresh board."""

    def __init__(self, wf: dict, board: str, verdicts: dict[str, list[str]], failing_first: bool = True):
        self.wf, self.board, self.failing_first = wf, board, failing_first
        self.steps = {s["id"]: s for s in wf["steps"]}
        self.verdicts = {k: list(v) for k, v in verdicts.items()}   # per step, in order; then "pass"
        self.cards: dict[str, list[str]] = {s: [] for s in self.steps}   # newest last
        self.step_of: dict[str, str] = {}
        self.outcome: dict[str, str] = {}
        self.began: dict[str, int] = {}
        self.ended: dict[str, int] = {}
        self.clock = 0
        self.rounds = {s: 1 for s in self.steps}
        self.stopped = ""
        from hermes_cli.kanban_db_boards import create_board
        create_board(board)

    # --- the real board ---
    def call(self, tool: str, worker: tuple[str, int] | None = None, **args) -> dict:
        from tools import kanban_tools
        for var in ("HERMES_KANBAN_TASK", "HERMES_KANBAN_RUN_ID"):
            os.environ.pop(var, None)
        if worker:
            os.environ["HERMES_KANBAN_TASK"], os.environ["HERMES_KANBAN_RUN_ID"] = worker[0], str(worker[1])
        try:
            reply = json.loads(getattr(kanban_tools, f"_handle_{tool}")({**args, "board": self.board}))
        finally:
            for var in ("HERMES_KANBAN_TASK", "HERMES_KANBAN_RUN_ID"):
                os.environ.pop(var, None)
        if reply.get("error"):
            raise Violation(f"kanban_{tool} refused: {reply['error']}")
        return reply

    def db(self, fn):
        from hermes_cli import kanban_db, kanban_db_connect
        conn = kanban_db_connect.connect(board=self.board)
        try:
            return fn(kanban_db, conn)
        finally:
            conn.close()

    def statuses(self) -> dict[str, str]:
        return self.db(lambda kb, c: {card: kb.get_task(c, card).status for card in self.step_of})

    # --- the graph ---
    def needs(self, step: str) -> list[str]:
        return self.steps[step].get("needs") or []

    def after(self, step: str) -> list[str]:
        """Every step that depends on `step`, in order."""
        found: list[str] = []
        for s in self.steps:                      # definitions list steps in dependency order
            if any(n == step or n in found for n in self.needs(s)):
                found.append(s)
        return found

    def tick(self) -> int:
        self.clock += 1
        return self.clock

    # --- the coordinator: what the rendered skill says ---
    def create(self, step: str, suffix: str = "", parents: list[str] | None = None) -> str:
        parents = [self.cards[n][-1] for n in self.needs(step)] if parents is None else parents
        card = self.call("create", title=f"{self.wf['name']}: {step}{suffix}",
                         assignee=self.steps[step].get("profile") or self.wf["coordinator"],
                         body=self.steps[step]["does"], parents=parents)["task_id"]
        self.cards[step].append(card)
        self.step_of[card] = step
        return card

    def wait_for_siblings(self, failed: list[str], status: dict[str, str]) -> bool:
        """Other checks of the same round still running: their findings go into the same fix."""
        return any(status[self.cards[s][-1]] in ("ready", "running") for s in self.after(self.target(failed)))

    def target(self, failed: list[str]) -> str:
        """The step the work goes back to: the earliest one, when several checks name different ones."""
        back = [self.steps[self.step_of[c]] for c in failed]
        return min((s.get("on_fail") or s.get("on_reject") for s in back), key=list(self.steps).index)

    def next_round(self, failed: list[str]) -> bool:
        """`failed`: blocked cards that send the work back. False when the workflow stops."""
        target = self.target(failed)
        if self.rounds[target] >= self.wf.get("max_fix_rounds", DEFAULT_FIX_ROUNDS):
            self.stopped = target
            return False
        self.rounds[target] += 1
        suffix = f" — round {self.rounds[target]}"
        downstream = self.after(target)
        started = [s for s in downstream if self.cards[s][-1] in self.began]
        waiting = [s for s in downstream if s not in started]
        self.create(target, suffix, parents=[])
        for step in started:
            self.create(step, suffix)
        for step in waiting:
            for need in self.needs(step):
                if need == target or need in started:
                    self.call("link", parent_id=self.cards[need][-1], child_id=self.cards[step][-1])
        for card in failed:                                      # last: until here they hold the gate
            self.call("complete", task_id=card,
                      summary=f"FAILED, superseded by {self.cards[self.step_of[card]][-1]}")
        return True

    # --- the profiles and the human ---
    def start(self, card: str) -> int:
        step = self.step_of[card]
        chain, todo = set(), [step]
        while todo:
            s = todo.pop()
            chain.add(s)
            todo += [n for n in self.needs(s) if n not in chain]
        for s in chain - {step}:
            last = self.cards[s][-1]
            if self.outcome.get(last) != "pass":
                raise Violation(f"`{step}` started while the newest `{s}` is {self.outcome.get(last, 'not done')}")
        self.began[card] = self.tick()
        for s in chain:
            for n in self.needs(s):
                if self.ended[self.cards[n][-1]] > self.began[self.cards[s][-1]]:
                    raise Violation(f"`{step}` started on a stale `{s}`: `{n}` was redone after it")
        run = self.db(lambda kb, c: kb.claim_task(c, card))
        if run is None:
            raise Violation(f"could not claim `{step}`")
        return run.current_run_id

    def finish(self, card: str, run: int) -> None:
        step = self.steps[self.step_of[card]]
        script = self.verdicts.get(step["id"])
        verdict = script.pop(0) if script else "pass"
        me = (card, run)
        if step.get("human"):
            self.call("block", worker=me, reason=step["asks"], kind="needs_input")
            self.call("comment", task_id=card, body=f"owner: {verdict}")
            if verdict == "pass":
                self.call("complete", task_id=card, summary="approved, and verified it happened")
        elif verdict == "pass":
            self.call("complete", worker=me, summary="done")
        else:
            self.call("comment", worker=me, task_id=card, body="findings")
            self.call("block", worker=me, reason="FAILED: see findings")
        self.outcome[card], self.ended[card] = verdict, self.tick()

    def execute(self) -> str:
        for step in self.steps:
            self.create(step)
        running: dict[str, int] = {}
        for _ in range(400):
            self.db(lambda kb, c: kb.recompute_ready(c))
            status = self.statuses()
            for card in [c for c in self.step_of if status[c] == "ready"]:
                running[card] = self.start(card)                 # the dispatcher starts all of them
            if running:                                          # and they finish one at a time
                card = self.next_to_finish(list(running))
                self.finish(card, running.pop(card))
            status = self.statuses()
            parked = [self.step_of[c] for c in self.step_of if status[c] == "triage"]
            if parked:
                raise Violation(f"`{parked[0]}` was parked in triage")
            failed = [c for c in self.step_of if self.outcome.get(c) == "fail" and status[c] == "blocked"]
            if failed and not self.wait_for_siblings(failed, status) and not self.next_round(failed):
                return f"stopped at {self.stopped}"
            if not failed and not running and "ready" not in self.statuses().values():
                break
        left = [s for s, cards in self.cards.items() if self.statuses()[cards[-1]] != "done"]
        if left:
            raise Violation(f"never finished: {', '.join(left)}")
        return "completed"

    def next_to_finish(self, cards: list[str]) -> str:
        """Checks about to fail report first or last; otherwise the newest card is the slowest."""
        fails = [c for c in cards if (self.verdicts.get(self.step_of[c]) or ["pass"])[0] == "fail"]
        passes = [c for c in cards if c not in fails]
        return (fails + passes if self.failing_first else passes + fails)[0]


def scenarios(wf: dict):
    """(label, workflow, verdicts, failing check reports first, expected outcome)"""
    back = {s["id"]: s.get("on_fail") or s.get("on_reject") for s in wf["steps"]}
    back = {k: v for k, v in back.items() if v}
    rounds = wf.get("max_fix_rounds", DEFAULT_FIX_ROUNDS)
    yield "everything passes", wf, {}, True, "completed"
    for step, target in back.items():
        human = next(s for s in wf["steps"] if s["id"] == step).get("human")
        what = "human asks for a change at" if human else "failed check:"
        yield f"{what} {step}", wf, {step: ["fail"]}, True, "completed"
        yield f"{what} {step}, reported last", wf, {step: ["fail"]}, False, "completed"
        if rounds > 2:
            yield f"{what} {step}, twice", wf, {step: ["fail", "fail"]}, True, "completed"
        yield f"{what} {step}, every round", wf, {step: ["fail"] * 9}, True, f"stopped at {target}"
    if len(back) > 1:
        patient = {**wf, "max_fix_rounds": 9}             # this many failures need more rounds than the default
        for first in (True, False):
            yield ("every step that can send work back does, once" + ("" if first else ", reported last"),
                   patient, {s: ["fail"] for s in back}, first, "completed")


def check_workflow(path: Path, source: Path) -> tuple[list[str], int, int]:
    """Runs in its own process, on boards in its own temporary directory."""
    lines, count, failures = [path.stem], 0, 0
    with tempfile.TemporaryDirectory(prefix="workflow-kanban-") as tmp:
        for var in [v for v in os.environ if v.startswith("HERMES_")]:
            del os.environ[var]
        os.environ.update(HOME=tmp, HERMES_HOME=f"{tmp}/.hermes", HERMES_KANBAN_HOME=f"{tmp}/.hermes")
        Path(tmp, ".hermes").mkdir()
        sys.path.insert(0, str(source))
        from hermes_cli import kanban_db
        if not kanban_db.kanban_db_path("check").resolve().is_relative_to(Path(tmp).resolve()):
            raise SystemExit("refusing to run: the board is not in the temporary directory")
        for label, wf, verdicts, failing_first, expected in scenarios(yaml.safe_load(path.read_text(encoding="utf-8"))):
            count += 1
            try:
                got = Run(wf, f"check-{count}", verdicts, failing_first).execute()
            except Violation as exc:
                got = f"VIOLATION: {exc}"
            ok = got == expected
            failures += not ok
            lines.append(f"  {'ok  ' if ok else 'FAIL'} {label}: {got}" + ("" if ok else f" (expected {expected})"))
    return lines, count, failures


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--hermes-source", required=True, type=Path, help="Hermes Agent source checkout")
    parser.add_argument("--workflow", action="append", help="only this workflow (repeatable)")
    args = parser.parse_args(argv)
    files = [p for p in sorted((ROOT / "workflows").glob("*.yaml")) if not args.workflow or p.stem in args.workflow]
    if not files:
        parser.error("no such workflow")
    total = failures = 0
    with ProcessPoolExecutor(max_workers=min(4, len(files), os.cpu_count() or 1), max_tasks_per_child=1,
                             mp_context=multiprocessing.get_context("spawn")) as pool:
        for lines, count, bad in pool.map(check_workflow, files, [args.hermes_source.resolve()] * len(files)):
            print("\n".join(lines), flush=True)
            total, failures = total + count, failures + bad
    print(f"\n{total - failures}/{total} runs as expected")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
