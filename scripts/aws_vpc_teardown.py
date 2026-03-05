import boto3
import os
from botocore.exceptions import ClientError
from aws_utils.common import load_state

ec2 = boto3.client("ec2")
STATE_PATH = "state/vpc_state.json"


# -----------------------------
# Teardown VPC from state file
# -----------------------------
def teardown_vpc():
    # Load state
    state = load_state(STATE_PATH)
    if not state or "vpc" not in state:
        print("No VPC state found. Nothing to tear down.")
        return

    vpc_id = state["vpc"]["vpc_id"]
    print(f"Starting teardown for VPC: {vpc_id}")

    # -----------------------------
    # 1. Disassociate Route Table
    # -----------------------------
    rt = state.get("route_table", {})
    rt_id = rt.get("rt_id")

    if rt_id:
        print(f"Processing route table: {rt_id}")

        for assoc in rt.get("associations", []):
            assoc_id = assoc["association_id"]
            try:
                ec2.disassociate_route_table(AssociationId=assoc_id)
                print(f"Disassociated route table: {assoc_id}")
            except ClientError as e:
                print(f"Error disassociating {assoc_id}: {e}")

    # -----------------------------
    # 2. Delete Route Table
    # -----------------------------
    if rt_id:
        try:
            ec2.delete_route_table(RouteTableId=rt_id)
            print(f"Deleted route table: {rt_id}")
        except ClientError as e:
            print(f"Error deleting route table {rt_id}: {e}")

    # -----------------------------
    # 3. Detach & Delete IGW
    # -----------------------------
    igw = state.get("internet_gateway", {})
    igw_id = igw.get("igw_id")

    if igw_id:
        print(f"Processing IGW: {igw_id}")

        try:
            ec2.detach_internet_gateway(InternetGatewayId=igw_id, VpcId=vpc_id)
            print(f"Detached IGW: {igw_id}")
        except ClientError as e:
            print(f"Error detaching IGW {igw_id}: {e}")

        try:
            ec2.delete_internet_gateway(InternetGatewayId=igw_id)
            print(f"Deleted IGW: {igw_id}")
        except ClientError as e:
            print(f"Error deleting IGW {igw_id}: {e}")

    # -----------------------------
    # 4. Delete Subnets
    # -----------------------------
    for subnet in state.get("subnets", []):
        subnet_id = subnet["subnet_id"]
        try:
            ec2.delete_subnet(SubnetId=subnet_id)
            print(f"Deleted subnet: {subnet_id}")
        except ClientError as e:
            print(f"Error deleting subnet {subnet_id}: {e}")

    # -----------------------------
    # 5. Delete VPC
    # -----------------------------
    try:
        ec2.delete_vpc(VpcId=vpc_id)
        print(f"Deleted VPC: {vpc_id}")
    except ClientError as e:
        print(f"Error deleting VPC {vpc_id}: {e}")

    # -----------------------------
    # 6. Remove state file
    # -----------------------------
    try:
        os.remove(STATE_PATH)
        print("Removed VPC state file.")
    except FileNotFoundError:
        pass

    print("VPC teardown complete.")


if __name__ == "__main__":
    teardown_vpc()
