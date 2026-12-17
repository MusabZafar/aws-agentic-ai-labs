"""Run every lab as a separate CLI without enabling AWS or reusing learner state."""

import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def main():
    labs = sorted(Path(__file__).parent.glob("labs/[0-9][0-9]-*/main.py"))
    if len(labs) != 15:
        raise RuntimeError("Expected 15 lab entry points")
    env = {
        **os.environ,
        "LANGSMITH_TRACING": "false",
        "LANGCHAIN_TRACING_V2": "false",
        "AWS_EC2_METADATA_DISABLED": "true",
    }
    with TemporaryDirectory() as state:
        for script in labs:
            name = script.parent.name
            args = [sys.executable, str(script)]
            if name.startswith(("09-", "11-")):
                args.extend(["--db", str(Path(state) / (name + ".sqlite"))])
            run = subprocess.run(
                args, check=False, env=env, capture_output=True, text=True, timeout=120
            )
            if run.returncode or not run.stdout.strip():
                raise RuntimeError(f"{name} failed\n{run.stdout}\n{run.stderr}")
            print("PASS", name, flush=True)


if __name__ == "__main__":
    main()
