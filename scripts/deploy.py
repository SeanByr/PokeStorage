import os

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


# Verify that the server is ready for deployment
run_command(
    [
        "set -e",
        "echo 'Connected to EC2 successfully'",
        "docker --version",
        "systemctl is-active docker",
        "systemctl is-active nginx",
        "curl -fsS http://localhost",
    ]
)
