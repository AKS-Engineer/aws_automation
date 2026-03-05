import os
import subprocess
import sys

VPC_STATE = "state/vpc_state.json"
SG_STATE = "state/sg_state.json"
EC2_STATE = "state/ec2_state.json"

def run_script(module_name):
    subprocess.run([sys.executable, "-m", module_name], check=True)

def teardown_full_stack():
    print("=== FULL STACK TEARDOWN START ===")

    # 1. EC2
    if os.path.exists(EC2_STATE):
        print("Tearing down EC2...")
        run_script("scripts.aws_ec2_teardown")
    else:
        print("No EC2 state, skipping.")

    # 2. SG
    if os.path.exists(SG_STATE):
        print("Tearing down Security Group...")
        run_script("scripts.aws_sg_teardown")
    else:
        print("No SG state, skipping.")

    # 3. VPC
    if os.path.exists(VPC_STATE):
        print("Tearing down VPC...")
        run_script("scripts.aws_vpc_teardown")
    else:
        print("No VPC state, skipping.")

    print("=== FULL STACK TEARDOWN COMPLETE ===")

if __name__ == "__main__":
    teardown_full_stack()
