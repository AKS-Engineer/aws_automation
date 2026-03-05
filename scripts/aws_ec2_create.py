import os
from aws_utils.aws_ec2 import create_instance

STATE_PATH = "state/ec2_state.json"


def create_full_ec2():
    if os.path.exists(STATE_PATH):
        print("EC2 state already exists. Refusing to create another instance.")
        print("Run aws_ec2_teardown.py first.")
        return

    # Updated to use t2.nano (matches module default)
    instance_id = create_instance(instance_type="t2.nano", name_prefix="My")
    print("EC2 Instance:", instance_id)
    print("State written to:", STATE_PATH)


if __name__ == "__main__":
    create_full_ec2()
