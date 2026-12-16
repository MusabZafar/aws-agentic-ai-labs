"""Exercise the AgentCore HTTP contract, package Linux ARM64 code, or deploy it."""

import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import boto3
from agent import application

from labkit.cli import run
from labkit.config import model_id, region
from labkit.model import parser, show

HERE = Path(__file__).parent
ARCHIVE = HERE / "dist" / "agent.zip"


def local(prompt):
    from starlette.testclient import TestClient

    with TestClient(application()) as client:
        ping = client.get("/ping")
        ping.raise_for_status()
        response = client.post("/invocations", json={"prompt": prompt})
        response.raise_for_status()
        return {"health": ping.json(), "result": response.json()}


def package():
    ARCHIVE.parent.mkdir(exist_ok=True)
    with TemporaryDirectory() as directory:
        subprocess.run(
            [
                "uv",
                "pip",
                "install",
                "--target",
                directory,
                "--python-platform",
                "aarch64-manylinux2014",
                "--python-version",
                "3.12",
                "--only-binary",
                ":all:",
                "--require-hashes",
                "-r",
                str(HERE / "requirements.txt"),
            ],
            check=True,
        )
        root = Path(directory)
        (root / "agent.py").write_bytes((HERE / "agent.py").read_bytes())
        with ZipFile(ARCHIVE, "w", compression=ZIP_DEFLATED) as archive:
            for file in sorted(root.rglob("*")):
                if (
                    file.is_file()
                    and "__pycache__" not in file.parts
                    and file.relative_to(root).parts[0] != "bin"
                ):
                    entry = ZipInfo(file.relative_to(root).as_posix())
                    entry.create_system = 3
                    entry.external_attr = 0o100644 << 16
                    archive.writestr(entry, file.read_bytes(), compress_type=ZIP_DEFLATED)
    return ARCHIVE


def creation(name, role, bucket, key):
    return {
        "agentRuntimeName": name,
        "roleArn": role,
        "agentRuntimeArtifact": {
            "codeConfiguration": {
                "code": {"s3": {"bucket": bucket, "prefix": key}},
                "runtime": "PYTHON_3_12",
                "entryPoint": ["agent.py"],
            }
        },
        "networkConfiguration": {"networkMode": "PUBLIC"},
        "environmentVariables": {"LAB_REGION": region(), "LAB_MODEL": model_id(), "LAB_LIVE": "1"},
    }


def deploy(name, role, bucket):
    archive = package()
    account = boto3.client("sts", region_name=region()).get_caller_identity()["Account"]
    key = f"lab12/{uuid4().hex}/agent.zip"
    s3 = boto3.client("s3", region_name=region())
    s3.upload_file(str(archive), bucket, key, ExtraArgs={"ExpectedBucketOwner": account})
    print(f"Uploaded s3://{bucket}/{key}", flush=True)
    control = boto3.client("bedrock-agentcore-control", region_name=region())
    result = control.create_agent_runtime(**creation(name, role, bucket, key))
    return {k: result[k] for k in ("agentRuntimeId", "agentRuntimeArn", "status")}


def invoke(arn, prompt):
    client = boto3.client("bedrock-agentcore", region_name=region())
    result = client.invoke_agent_runtime(
        agentRuntimeArn=arn,
        runtimeSessionId=str(uuid4()),
        payload=json.dumps({"prompt": prompt}).encode(),
        contentType="application/json",
        accept="application/json",
    )
    with result["response"] as stream:
        return json.loads(stream.read())


def main() -> None:
    cli = parser(__doc__)
    cli.add_argument(
        "action",
        choices=["local", "package", "deploy", "status", "invoke"],
        nargs="?",
        default="local",
    )
    cli.add_argument("--bucket")
    cli.add_argument("--role")
    cli.add_argument("--name", default="Lab12Assistant")
    cli.add_argument("--arn")
    cli.add_argument("--id")
    cli.add_argument("--prompt", default="What does a Bedrock agent do?")
    args = cli.parse_args()
    if args.action == "local":
        show(local(args.prompt))
    elif args.action == "package":
        show({"archive": package()})
    elif not args.live:
        cli.error("Cloud actions require --live")
    elif args.action == "deploy" and args.bucket and args.role:
        show(deploy(args.name, args.role, args.bucket))
    elif args.action == "status" and args.id:
        client = boto3.client("bedrock-agentcore-control", region_name=region())
        response = client.get_agent_runtime(agentRuntimeId=args.id)
        show({key: response.get(key) for key in ("status", "failureReason", "agentRuntimeArn")})
    elif args.action == "invoke" and args.arn:
        show(invoke(args.arn, args.prompt))
    else:
        cli.error("deploy needs --bucket and --role, status needs --id, invoke needs --arn")


if __name__ == "__main__":
    run(main)
