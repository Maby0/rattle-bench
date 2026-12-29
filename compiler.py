"""Asks the benchmark's copy of the playground's compiler function (AWS Lambda `rattle-bench`) to build, prove or run a program.

It uses the AWS CLI with your own sign-in: AWS_PROFILE=your-profile.
"""
import json
import os
import subprocess
import tempfile
import time

FUNCTION = os.environ.get("RATTLE_FUNCTION", "rattle-bench")
REGION = os.environ.get("AWS_REGION", "eu-north-1")
TACTIC = "pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic\n"


def ask(source, mode, stdin="", crate="task", compiler="foundation"):
    """mode "prove" checks the proofs with the compiler's default tactic, then runs; "fast" builds and runs with no proofs."""
    files = {"src/main.rt": source}
    if mode == "prove":
        files["proofs/Lib.antt"] = TACTIC
    request = {"files": files, "crate": crate, "mode": mode, "stdin": stdin, "compiler": compiler}
    event = {"requestContext": {"http": {"method": "POST"}}, "body": json.dumps(request)}
    for attempt in range(4):
        with tempfile.TemporaryDirectory() as folder:
            payload, out = os.path.join(folder, "event.json"), os.path.join(folder, "out.json")
            with open(payload, "w") as file:
                json.dump(event, file)
            done = subprocess.run(
                ["aws", "lambda", "invoke", "--region", REGION, "--function-name", FUNCTION, "--cli-binary-format", "raw-in-base64-out",
                 "--cli-read-timeout", "150", "--payload", "file://" + payload, out], capture_output=True, text=True)
            if done.returncode == 0:
                with open(out) as file:
                    answer = json.load(file)
                if "body" in answer:
                    return json.loads(answer["body"])
        time.sleep(3 * (attempt + 1))
    raise RuntimeError("the compiler function did not answer: " + done.stderr[-300:])
