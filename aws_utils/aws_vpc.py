import boto3
import re
from aws_utils.common import load_state, save_state

ec2 = boto3.client("ec2")
STATE_PATH = "state/vpc_state.json"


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
# Create VPC
# -----------------------------
def create_vpc(cidr_block, name_prefix="My"):
    prefix = validate_prefix(name_prefix)

    response = ec2.create_vpc(CidrBlock=cidr_block)
    vpc_id = response["Vpc"]["VpcId"]

    tag_resource(vpc_id, f"{prefix}-VPC")

    # Save state incrementally
    state = load_state(STATE_PATH)
    state["vpc"] = {
        "vpc_id": vpc_id,
        "cidr": cidr_block,
        "name_prefix": prefix
    }
    save_state(STATE_PATH, state)

    return vpc_id


# -----------------------------
# Create Subnet
# -----------------------------
def create_subnet(vpc_id, cidr_block, az, name_prefix="My"):
    prefix = validate_prefix(name_prefix)

    response = ec2.create_subnet(
        VpcId=vpc_id,
        CidrBlock=cidr_block,
        AvailabilityZone=az
    )
    subnet_id = response["Subnet"]["SubnetId"]

    # Example name: My-Subnet-us-east-1a
    tag_resource(subnet_id, f"{prefix}-Subnet-{az}")

    # Save state incrementally
    state = load_state(STATE_PATH)
    subnets = state.get("subnets", [])
    subnets.append({
        "subnet_id": subnet_id,
        "cidr": cidr_block,
        "az": az,
        "name_prefix": prefix
    })
    state["subnets"] = subnets
    save_state(STATE_PATH, state)

    return subnet_id


# -----------------------------
# Create Internet Gateway
# -----------------------------
def create_internet_gateway(name_prefix="My"):
    prefix = validate_prefix(name_prefix)

    response = ec2.create_internet_gateway()
    igw_id = response["InternetGateway"]["InternetGatewayId"]

    tag_resource(igw_id, f"{prefix}-IGW")

    # Save state incrementally
    state = load_state(STATE_PATH)
    state["internet_gateway"] = {
        "igw_id": igw_id,
        "name_prefix": prefix
    }
    save_state(STATE_PATH, state)

    return igw_id


def attach_igw(vpc_id, igw_id):
    ec2.attach_internet_gateway(
        VpcId=vpc_id,
        InternetGatewayId=igw_id
    )


# -----------------------------
# Create Route Table
# -----------------------------
def create_route_table(vpc_id, name_prefix="My"):
    prefix = validate_prefix(name_prefix)

    response = ec2.create_route_table(VpcId=vpc_id)
    rt_id = response["RouteTable"]["RouteTableId"]

    tag_resource(rt_id, f"{prefix}-RT")

    # Save state incrementally
    state = load_state(STATE_PATH)
    state["route_table"] = {
        "rt_id": rt_id,
        "name_prefix": prefix,
        "associations": [],
        "routes": []
    }
    save_state(STATE_PATH, state)

    return rt_id


# -----------------------------
# Create Route
# -----------------------------
def create_route(route_table_id, destination, target):
    ec2.create_route(
        RouteTableId=route_table_id,
        DestinationCidrBlock=destination,
        GatewayId=target
    )

    # Save state incrementally
    state = load_state(STATE_PATH)
    rt = state.get("route_table", {})
    routes = rt.get("routes", [])
    routes.append({
        "destination": destination,
        "target": target
    })
    rt["routes"] = routes
    state["route_table"] = rt
    save_state(STATE_PATH, state)


# -----------------------------
# Associate Route Table
# -----------------------------
def associate_route_table(route_table_id, subnet_id):
    response = ec2.associate_route_table(
        RouteTableId=route_table_id,
        SubnetId=subnet_id
    )
    assoc_id = response["AssociationId"]

    # Save state incrementally
    state = load_state(STATE_PATH)
    rt = state.get("route_table", {})
    associations = rt.get("associations", [])
    associations.append({
        "association_id": assoc_id,
        "subnet_id": subnet_id
    })
    rt["associations"] = associations
    state["route_table"] = rt
    save_state(STATE_PATH, state)

    return assoc_id
