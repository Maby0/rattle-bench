#!/usr/bin/env python3
"""Runs the benchmark: each model writes each task's function body in two arms, and every accepted answer is judged.

    plain arm   accepted when the program builds and its sample call runs
    proved arm  accepted when the compiler proves it

Both arms see the same words, signature and contract; only the check and what it sends back differ.

    AWS_PROFILE=your-profile python3 run.py --models haiku sonnet --repeats 3 --out results/pilot.jsonl
"""
import argparse
import json
import os
import re
import threading
from concurrent.futures import ThreadPoolExecutor

import compiler
import model as models
from tasks import SETS, function, judge, program

ROUNDS = 5
SYSTEM = """You write function bodies in Rattle, a language with Rust's syntax and semantics (the file starts with #![dialect(Rust)]).

What differs from Rust:
- A function can carry a contract after its signature: `requires { ... }` is what callers must guarantee, `ensures { ... }` is what the function guarantees about `result`. Contracts are mathematics over unbounded numbers: in a contract `a + b` never overflows. `≡` is equality, `≤` is at most, `→` is implies.
- `#[total]` means the function returns on every input its `requires` allows: it never panics and never loops forever.
- Inside a body, `prove! { fact };` states a fact for the prover to establish and then rely on. It is optional and compiles to nothing.

You are given a task and the function's signature and contract. Reply with the function BODY only: the statements that go between the braces, in one ```rust code block, with no signature, no braces around it and no other functions. Only `core` and `std` are available."""

CHECKS = {
    "plain": "Your body will be compiled and the program run once on a sample call.",
    "proved": "Your body will be compiled and the compiler must then PROVE, for every possible input, that it meets the contract and #[total]. It is rejected if any goal is left unproved.",
}
lock = threading.Lock()


def body_of(text):
    blocks = re.findall(r"```(?:rust|rattle)?\n(.*?)```", text, re.S)
    body = (blocks[-1] if blocks else text).strip("\n")
    return "\n".join("    " + line if line.strip() else line for line in body.splitlines())


def check(task, body, arm):
    """Returns (accepted, what to tell the model if not, the stage it stopped at)."""
    answer = compiler.ask(program(task, body), "prove" if arm == "proved" else "fast")
    stage = answer.get("stage")
    if arm == "proved":
        return bool(answer.get("proved")), answer.get("stderr", "")[-3500:], stage
    return stage == "run" and bool(answer.get("ok")), (answer.get("stderr", "") or answer.get("stdout", ""))[-3500:], stage


def one(task, name, arm, repeat):
    first = "Task: %s\n\n%s\n\n```rust\n%s```\n" % (task["statement"], CHECKS[arm], function(task, "    // your body"))
    prompt, rounds, dollars, exact, accepted = first, [], 0.0, name, False
    for number in range(1, ROUNDS + 1):
        text, cost, exact = models.ask(name, SYSTEM, prompt)
        dollars += cost
        body = body_of(text)
        accepted, said, stage = check(task, body, arm)
        rounds.append({"body": body, "accepted": accepted, "stage": stage, "said": said if not accepted else ""})
        if accepted:
            break
        prompt = first + "".join("\nYour attempt %d:\n```rust\n%s\n```\nIt was rejected. The compiler said:\n```\n%s\n```\n" % (i + 1, r["body"], r["said"])
                                 for i, r in enumerate(rounds)) + "\nReply with a corrected body only."
    row = {"task": task["id"], "model": exact, "asked": name, "arm": arm, "repeat": repeat, "accepted": accepted,
           "rounds": len(rounds), "dollars": round(dollars, 5), "history": rounds, "failed": []}
    if accepted:
        row["failed"] = [{"input": n, "expected": e, "got": g} for n, e, g in judge(task, rounds[-1]["body"], compiler.ask) if e != g]
    row["outcome"] = "not accepted" if not accepted else ("escaped bug" if row["failed"] else "correct")
    return row


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--models", nargs="+", default=["haiku", "sonnet"])
    args.add_argument("--arms", nargs="+", default=["plain", "proved"])
    args.add_argument("--tasks", nargs="*")
    args.add_argument("--set", default="hard", choices=sorted(SETS))
    args.add_argument("--repeats", type=int, default=3)
    args.add_argument("--out", default="results/pilot.jsonl")
    args = args.parse_args()
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    done = set()
    if os.path.exists(args.out):
        done = {(r["task"], r["asked"], r["arm"], r["repeat"]) for r in map(json.loads, open(args.out))}
    jobs = [(t, m, a, r) for t in SETS[args.set] if not args.tasks or t["id"] in args.tasks for m in args.models for a in args.arms
            for r in range(args.repeats) if (t["id"], m, a, r) not in done]

    def go(job):
        try:
            row = one(*job)
        except Exception as error:  # one lost run must not lose the rest; it is run again next time
            print("LOST %s %s %s: %s" % (job[0]["id"], job[1], job[2], str(error)[:200]), flush=True)
            return
        with lock, open(args.out, "a") as file:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")
        print("%-12s %-8s %-7s #%d  %-13s rounds %d" % (row["task"], row["asked"], row["arm"], row["repeat"], row["outcome"], row["rounds"]), flush=True)

    with ThreadPoolExecutor(4) as pool:  # the compiler function takes four at a time
        list(pool.map(go, jobs))


if __name__ == "__main__":
    main()
