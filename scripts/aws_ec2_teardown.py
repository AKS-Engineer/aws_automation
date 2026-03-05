import boto3
import os
from botocore.exceptions import ClientError
from aws_utils.common import load_state

ec2 = boto3.client("ec2")
STATE_PATH = "state/ec2_state.json"


# -----------------------------
# Teardown EC2 Instance
# -----------------------------
def teardown_ec2():
    state = load_state(STATE_PATH)
    if not state or "ec2" not in state:
        print("No EC2 state found. Nothing to tear down.")
        return

    instance_id = state["ec2"]["instance_id"]
    print(f"Terminating EC2 instance: {instance_id}")

    try:
        ec2.terminate_instances(InstanceIds=[instance_id])
    except ClientError as e:
        print(f"Error terminating instance {instance_id}: {e}")

    # Wait for termination
    waiter = ec2.get_waiter("instance_terminated")
    try:
        waiter.wait(InstanceIds=[instance_id])
        print(f"Instance terminated: {instance_id}")
    except Exception as e:
        print(f"Error waiting for termination: {e}")

    # Remove state file
    try:
        os.remove(STATE_PATH)
        print("Removed EC2 state file.")
    except FileNotFoundError:
        pass

    print("EC2 teardown complete.")


if __name__ == "__main__":
    teardown_ec2()
