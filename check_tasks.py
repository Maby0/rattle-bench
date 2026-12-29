#!/usr/bin/env python3
"""Checks the tasks themselves before any model sees them: each reference body proves and passes every hidden
input, and each natural mistake builds, is refused by a proved build, and fails a hidden input."""
import sys
from concurrent.futures import ThreadPoolExecutor
from compiler import ask
from tasks import SETS, program, judge
TASKS = SETS[sys.argv[1]]

def check(task):
    out = []
    ref = ask(program(task, task["reference"]), "prove")
    out.append("reference proves: %s" % ("yes" if ref.get("proved") else "NO\n" + ref.get("stderr", "")[-1100:]))
    bad = [r for r in judge(task, task["reference"], ask) if r[1] != r[2]]
    out.append("reference passes hidden inputs: %s" % ("yes" if not bad else "NO %s" % bad))
    wrong = ask(program(task, task["wrong"]), "prove")
    out.append("mistake refused by proof: %s" % ("yes" if wrong.get("stage") == "prove" else "NO (stage %s)" % wrong.get("stage") + wrong.get("stderr", "")[:600]))
    built = ask(program(task, task["wrong"]), "fast")
    caught = [r for r in judge(task, task["wrong"], ask) if r[1] != r[2]]
    out.append("mistake builds unproved: %s; hidden inputs catch it: %s" % (built.get("stage") == "run", ["%s -> %s" % (r[0], r[2]) for r in caught][:3] or "NO"))
    return task["id"], out

wanted = sys.argv[2:]
with ThreadPoolExecutor(4) as pool:
    for name, out in pool.map(check, [t for t in TASKS if not wanted or t["id"] in wanted]):
        print("== " + name)
        for row in out: print("   " + row)
