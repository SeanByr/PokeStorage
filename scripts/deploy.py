import os
import shlex
from pathlib import Path

import boto3
from botocore.exceptions import WaiterError


# Connect to AWS Systems Manager
ssm = boto3.client("ssm", region_name="us-east-1")

instance_id = os.environ["EC2_INSTANCE_ID"]
repository = os.environ["GITHUB_REPOSITORY"]
commit = os.environ["GITHUB_SHA"]
db_host = os.environ["DB_HOST"]


def run_command(commands):
    # Execute shell commands on EC2
    response = ssm.send_command(
        InstanceIds=[instance_id],
        DocumentName="AWS-RunShellScript",
        Parameters={"commands": commands},
    )

    command_id = response["Command"]["CommandId"]

    # Wait for the remote command to finish
    waiter = ssm.get_waiter("command_executed")

    try:
        waiter.wait(
            CommandId=command_id,
            InstanceId=instance_id,
            WaiterConfig={
                "Delay": 5,
                "MaxAttempts": 120,
            },
        )

    except WaiterError:
        # Display remote errors within GitHub Actions
        result = ssm.get_command_invocation(
            CommandId=command_id,
            InstanceId=instance_id,
        )

        print(result["StandardOutputContent"])
        print(result["StandardErrorContent"])

        raise

    result = ssm.get_command_invocation(
        CommandId=command_id,
        InstanceId=instance_id,
    )

    print(result["StandardOutputContent"])


def deploy_script(filename, *arguments):
    # Read the deployment script from the repository
    script = Path(filename).read_text()

    # Escape arguments before passing them to Bash
    args = shlex.join(arguments)

    run_command([f"bash -s -- {args} <<'DEPLOY_SCRIPT'\n{script}\nDEPLOY_SCRIPT"])


if __name__ == "__main__":
    print("Deploying backend...")

    deploy_script(
        "scripts/deploy-backend.sh",
        repository,
        commit,
        db_host,
    )

    print("Deploying frontend...")

    deploy_script(
        "scripts/deploy-frontend.sh",
        repository,
        commit,
    )

    # Verify the application after deployment
    print("Running smoke tests...")

    deploy_script("scripts/smoke-test.sh")

    print("Application deployed successfully")
