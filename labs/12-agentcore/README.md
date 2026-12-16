# Lab 12 · AgentCore deployment

**Advanced** · Test, package, deploy and invoke an HTTP runtime.

Run [setup](../../README.md#run-your-first-lab) once. From `labs/12-agentcore`, try the following in PowerShell.

```powershell
uv run main.py local
uv run main.py package
```

The local test runs GET `/ping` and POST `/invocations` in process. Look for a healthy status and an echoed prompt. The second command creates `dist/agent.zip` with [agent.py](agent.py) and hash-pinned Python dependencies targeting Linux ARM64. It needs package access or cached wheels. The [HTTP application](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-http-protocol-contract.html) listens on port 8080 in the hosted runtime.

## Optional AWS deployment

Use the [AWS setup](../../README.md#connect-to-aws) and a sandbox with [AgentCore permissions](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-permissions.html). Provide an existing private S3 bucket owned by the caller's account in the runtime region. The execution role must trust AgentCore and allow runtime operations, logging, access to the ZIP and Bedrock invocation. The deployer needs S3 upload, permission to pass that role, and runtime create, get and invoke access. Check [direct code deployment](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-get-started-code-deploy-python.html) before provisioning. Charges may apply.

Replace the example values below. Deploy builds a fresh archive, uploads it to a unique S3 key and creates a runtime using public network mode. Save the printed key, runtime ID and ARN. Choose a unique name for another deployment.

```powershell
$bucket = "your-lab-bucket"
$role = "arn:aws:iam::123456789012:role/YourAgentCoreRole"
uv run main.py deploy --live --bucket $bucket --role $role --name Lab12Assistant
uv run main.py status --live --id "YOUR_RUNTIME_ID"
```

Wait for `READY` before invoking the default endpoint. If creation fails, inspect the returned failure reason and the role's access to the uploaded key.

```powershell
uv run main.py invoke --live --arn "YOUR_RUNTIME_ARN" --prompt "Explain Bedrock in one sentence"
```

The hosted application calls Bedrock with the model and region captured during deployment. After the exercise, delete the lab runtime in the AgentCore console and remove only its uploaded ZIP from S3. Check the printed key even if creation failed after upload. Review retained log groups and object versions under your account's retention policy. Leave shared roles and buckets intact.

## Verify

```powershell
uv run pytest -q test_lab.py
```

[All labs](../../README.md#lab-directory) · [Implementation](main.py) · [Tests](test_lab.py)
