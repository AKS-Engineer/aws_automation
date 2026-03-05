import os
from aws_utils.aws_sg import create_security_group, add_ingress_rule

STATE_PATH = "state/sg_state.json"


def create_full_sg():
    if os.path.exists(STATE_PATH):
        print("SG state already exists. Refusing to create another SG.")
        print("Run aws_sg_teardown.py first.")
        return

    sg_id = create_security_group(name_prefix="My", description="My SG")
    print("Security Group:", sg_id)

    add_ingress_rule("tcp", 22, "0.0.0.0/0")
    add_ingress_rule("tcp", 80, "0.0.0.0/0")

    print("Full SG created successfully.")
    print("State written to:", STATE_PATH)


if __name__ == "__main__":
    create_full_sg()
