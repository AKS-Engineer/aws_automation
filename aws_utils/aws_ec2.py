import boto3
import re
from botocore.exceptions import ClientError
from aws_utils.common import load_state, save_state

ec2 = boto3.client("ec2")
ssm = boto3.client("ssm")

EC2_STATE_PATH = "state/ec2_state.json"
SG_STATE_PATH = "state/sg_state.json"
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
# Resolve Ubuntu 24.04 AMI via SSM Parameter Store
# -----------------------------
def resolve_ami():
    response = ssm.get_parameter(
        Name="/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp2/ami-id"
    )
    return response["Parameter"]["Value"]


# -----------------------------
# Create EC2 Instance
# -----------------------------
def create_instance(instance_type="t2.nano", name_prefix="My"):
    prefix = validate_prefix(name_prefix)

    # Load SG state
    sg_state = load_state(SG_STATE_PATH)
    if "security_group" not in sg_state:
        raise RuntimeError("SG state not found. Cannot create EC2 instance.")
    sg_id = sg_state["security_group"]["sg_id"]

    # Load VPC state to get subnet
    vpc_state = load_state(VPC_STATE_PATH)
    if "subnets" not in vpc_state or len(vpc_state["subnets"]) == 0:
        raise RuntimeError("No subnets found in VPC state.")
    subnet_id = vpc_state["subnets"][0]["subnet_id"]

    # Resolve AMI
    ami_id = resolve_ami()

    # Launch instance
    response = ec2.run_instances(
        ImageId=ami_id,
        InstanceType=instance_type,
        MaxCount=1,
        MinCount=1,
        NetworkInterfaces=[
            {
                "DeviceIndex": 0,
                "SubnetId": subnet_id,
                "Groups": [sg_id],
                "AssociatePublicIpAddress": True
            }
        ],
        TagSpecifications=[
            {
                "ResourceType": "instance",
                "Tags": [{"Key": "Name", "Value": f"{prefix}-EC2"}]
            }
        ]
    )

    instance_id = response["Instances"][0]["InstanceId"]

    # Save EC2 state
    state = {
        "ec2": {
            "instance_id": instance_id,
            "name_prefix": prefix,
            "instance_type": instance_type,
            "ami_id": ami_id,
            "subnet_id": subnet_id,
            "sg_id": sg_id
        }
    }
    save_state(EC2_STATE_PATH, state)

    return instance_id
