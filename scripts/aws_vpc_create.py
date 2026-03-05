import os
from aws_utils.common import load_state
from aws_utils.aws_vpc import (
    create_vpc,
    create_subnet,
    create_internet_gateway,
    attach_igw,
    create_route_table,
    create_route,
    associate_route_table
)

STATE_PATH = "state/vpc_state.json"

# Declarative parameters
VPC_CIDR = "10.0.0.0/16"
PUBLIC_SUBNET_CIDR = "10.0.1.0/24"
AZ = "us-east-1a"
PREFIX = "My"


def create_full_vpc():
    # Prevent accidental double-creation
    if os.path.exists(STATE_PATH):
        print("VPC state already exists. Refusing to create a second VPC.")
        print("Run aws-vpc-teardown.py first.")
        return

    # 1. Create VPC
    vpc_id = create_vpc(VPC_CIDR, name_prefix=PREFIX)
    print("VPC:", vpc_id)

    # 2. Create Internet Gateway
    igw_id = create_internet_gateway(name_prefix=PREFIX)
    print("IGW:", igw_id)

    attach_igw(vpc_id, igw_id)

    # 3. Create a public subnet
    subnet_id = create_subnet(
        vpc_id,
        PUBLIC_SUBNET_CIDR,
        AZ,
        name_prefix=PREFIX
    )
    print("Subnet:", subnet_id)

    # 4. Create route table
    rt_id = create_route_table(vpc_id, name_prefix=PREFIX)
    print("Route Table:", rt_id)

    # 5. Add route to IGW
    create_route(rt_id, "0.0.0.0/0", igw_id)

    # 6. Associate route table with subnet
    associate_route_table(rt_id, subnet_id)

    print("Full VPC created successfully.")
    print("State written to:", STATE_PATH)


if __name__ == "__main__":
    create_full_vpc()
