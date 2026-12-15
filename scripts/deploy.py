import os
import shlex
from pathlib import Path

import boto3


# Connect to AWS Systems Manager
ssm = boto3.client("ssm", region_name="us-east-1")

instance_id = os.environ["EC2_INSTANCE_ID"]


def run_command(commands):
    # Execute shell commands on the EC2 instance
    response = ssm.send_command(
        InstanceIds=[instance_id],
        DocumentName="AWS-RunShellScript",
        Parameters={"commands": commands},
    )

    command_id = response["Command"]["CommandId"]

    # Wait for the remote commands to finish
    waiter = ssm.get_waiter("command_executed")

    waiter.wait(
        CommandId=command_id,
        InstanceId=instance_id,
        WaiterConfig={
            "Delay": 5,
            "MaxAttempts": 120,
        },
    )

    # Retrieve the command output
    result = ssm.get_command_invocation(
        CommandId=command_id,
        InstanceId=instance_id,
    )

    print(result["StandardOutputContent"])


# Retrieve the repository and commit from GitHub Actions
repository = os.environ["GITHUB_REPOSITORY"]
commit = os.environ["GITHUB_SHA"]


def deploy_frontend():
    # Read the frontend deployment script
    script = Path("scripts/deploy-frontend.sh").read_text()

    # Execute the script on EC2
    run_command(
        [
            f"bash -s -- {shlex.quote(repository)} "
            f"{shlex.quote(commit)} <<'DEPLOY_SCRIPT'\n"
            f"{script}\n"
            "DEPLOY_SCRIPT"
        ]
    )


if __name__ == "__main__":
    deploy_frontend()
