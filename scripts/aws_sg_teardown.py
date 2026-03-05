import boto3
import os
from botocore.exceptions import ClientError
from aws_utils.common import load_state

ec2 = boto3.client("ec2")
STATE_PATH = "state/sg_state.json"


# -----------------------------
# Teardown Security Group
# -----------------------------
def teardown_sg():
    state = load_state(STATE_PATH)
    if not state or "security_group" not in state:
        print("No SG state found. Nothing to tear down.")
        return

    sg_id = state["security_group"]["sg_id"]
    print(f"Starting teardown for Security Group: {sg_id}")

    # -----------------------------
    # 1. Remove inbound rules
    # -----------------------------
    for rule in state.get("inbound_rules", []):
        try:
            ec2.revoke_security_group_ingress(
                GroupId=sg_id,
                IpPermissions=[
                    {
                        "IpProtocol": rule["protocol"],
                        "FromPort": rule["port"],
                        "ToPort": rule["port"],
                        "IpRanges": [{"CidrIp": rule["cidr"]}]
                    }
                ]
            )
            print(f"Removed rule: {rule}")
        except ClientError as e:
            print(f"Error removing rule {rule}: {e}")

    # -----------------------------
    # 2. Delete Security Group
    # -----------------------------
    try:
        ec2.delete_security_group(GroupId=sg_id)
        print(f"Deleted Security Group: {sg_id}")
    except ClientError as e:
        print(f"Error deleting SG {sg_id}: {e}")

    # -----------------------------
    # 3. Remove state file
    # -----------------------------
    try:
        os.remove(STATE_PATH)
        print("Removed SG state file.")
    except FileNotFoundError:
        pass

    print("SG teardown complete.")


if __name__ == "__main__":
    teardown_sg()
