"""Asks a Claude model for text through the Claude Code command line, so it runs on a Claude subscription.

No tools, no settings, and our own system prompt in place of Claude Code's: as close to the bare model as it gets.
"""
import json
import subprocess
import tempfile


def ask(model, system, prompt):
    """Returns (text, dollars at list price, exact model name)."""
    for attempt in range(3):
        with tempfile.TemporaryDirectory() as empty:
            done = subprocess.run(["claude", "-p", prompt, "--model", model, "--tools", "", "--system-prompt", system,
                                   "--output-format", "json", "--setting-sources", ""],
                                  capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd=empty, timeout=600)
        try:
            answer = json.loads(done.stdout)
            if not answer.get("is_error"):
                return answer["result"], answer.get("total_cost_usd", 0), next(iter(answer.get("modelUsage", {})), model)
        except (ValueError, KeyError):
            pass
    raise RuntimeError("the model did not answer: " + (done.stdout or done.stderr)[-400:])
