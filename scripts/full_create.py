import os
import subprocess
import sys

VPC_STATE = "state/vpc_state.json"
SG_STATE = "state/sg_state.json"
EC2_STATE = "state/ec2_state.json"

def run_script(module_name):
    subprocess.run([sys.executable, "-m", module_name], check=True)

def create_full_stack():
    print("=== FULL STACK CREATE START ===")

    if not os.path.exists(VPC_STATE):
        print("Creating VPC...")
        run_script("scripts.aws_vpc_create")
    else:
        print("VPC already exists, skipping.")

    if not os.path.exists(SG_STATE):
        print("Creating Security Group...")
        run_script("scripts.aws_sg_create")
    else:
        print("SG already exists, skipping.")

    if not os.path.exists(EC2_STATE):
        print("Creating EC2 instance...")
        run_script("scripts.aws_ec2_create")
    else:
        print("EC2 already exists, skipping.")

    print("=== FULL STACK CREATE COMPLETE ===")

if __name__ == "__main__":
    create_full_stack()
