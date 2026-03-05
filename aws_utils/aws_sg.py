import boto3
import re
from botocore.exceptions import ClientError
from aws_utils.common import load_state, save_state

ec2 = boto3.client("ec2")
STATE_PATH = "state/sg_state.json"
VPC_STATE_PATH = "state/vpc_state.json"


# -----------------------------
# Helper: Validate name prefix
# -----------------------------
def validate_prefix(prefix):
    if not isinstance(prefix, str):
        raise ValueError("name_prefix must be a string")
    if not re.match(r"^[A-Za-z0-9-_]+$", prefix):
        raise ValueError("name_prefix contains invalid characters")
    return prefix


# -----------------------------
# Helper: Tag any AWS resource
# -----------------------------
def tag_resource(resource_id, name):
    ec2.create_tags(
        Resources=[resource_id],
        Tags=[{"Key": "Name", "Value": name}]
    )


# -----------------------------
# Create Security Group
# -----------------------------
def create_security_group(name_prefix="My", description="My security group"):
    prefix = validate_prefix(name_prefix)

    # Load VPC state to get VPC ID
    vpc_state = load_state(VPC_STATE_PATH)
    if "vpc" not in vpc_state:
        raise RuntimeError("VPC state not found. Cannot create Security Group.")

    vpc_id = vpc_state["vpc"]["vpc_id"]

    response = ec2.create_security_group(
        GroupName=f"{prefix}-SG",
        Description=description,
        VpcId=vpc_id
    )
    sg_id = response["GroupId"]

    tag_resource(sg_id, f"{prefix}-SG")

    # Save SG state
    state = {
        "security_group": {
            "sg_id": sg_id,
            "name_prefix": prefix,
            "description": description,
            "vpc_id": vpc_id
        },
        "inbound_rules": []
    }
    save_state(STATE_PATH, state)

    return sg_id


# -----------------------------
# Add Inbound Rule
# -----------------------------
def add_ingress_rule(protocol, port, cidr):
    state = load_state(STATE_PATH)
    if "security_group" not in state:
        raise RuntimeError("SG state not found. Cannot add rule.")

    sg_id = state["security_group"]["sg_id"]

    try:
        ec2.authorize_security_group_ingress(
            GroupId=sg_id,
            IpPermissions=[
                {
                    "IpProtocol": protocol,
                    "FromPort": port,
                    "ToPort": port,
                    "IpRanges": [{"CidrIp": cidr}]
                }
            ]
        )
    except ClientError as e:
        if "InvalidPermission.Duplicate" not in str(e):
            raise

    # Update state
    rules = state.get("inbound_rules", [])
    rules.append({
        "protocol": protocol,
        "port": port,
        "cidr": cidr
    })
    state["inbound_rules"] = rules
    save_state(STATE_PATH, state)

    return True
