"""Sends a whole project (several files) to the compiler function. Used to try the examples in this folder."""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import compiler

def ask(files, mode="prove", crate="task"):
    event = {"requestContext": {"http": {"method": "POST"}}, "body": json.dumps({"files": files, "crate": crate, "mode": mode, "stdin": "", "compiler": "foundation"})}
    with tempfile.TemporaryDirectory() as d:
        json.dump(event, open(d + "/e", "w"))
        subprocess.run(["aws", "lambda", "invoke", "--region", compiler.REGION, "--function-name", compiler.FUNCTION, "--cli-binary-format", "raw-in-base64-out",
                        "--cli-read-timeout", "150", "--payload", "file://" + d + "/e", d + "/o"], check=True, capture_output=True)
        return json.loads(json.load(open(d + "/o"))["body"])
