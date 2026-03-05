import boto3

ec2 = boto3.client("ec2")

def list_vpcs():
    vpcs = ec2.describe_vpcs().get("Vpcs", [])
    print(type(vpcs))
    for vpc in vpcs:
        print(f"VPC ID: {vpc['VpcId']}  CIDR: {vpc['CidrBlock']}")

def list_subnets():
    subnets = ec2.describe_subnets().get("Subnets", [])
    print(type(subnets))
    for sn in subnets:
        print(f"Subnet ID: {sn['SubnetId']}  CIDR: {sn['CidrBlock']}  AZ: {sn['AvailabilityZone']}")

def list_route_tables():
    rts = ec2.describe_route_tables().get("RouteTables", [])
    print(type(rts))
    for rt in rts:
        print(f"RouteTable ID: {rt['RouteTableId']}")
        for route in rt.get("Routes", []):
            target = route.get("GatewayId") or route.get("NatGatewayId") or route.get("TransitGatewayId")
            print(f"  Destination: {route.get('DestinationCidrBlock')}  Target: {target}")

if __name__ == "__main__":
    print("\n--- VPCs ---")
    list_vpcs()
    print("\n--- Subnets ---")
    list_subnets()
    print("\n--- Route Tables ---")
    list_route_tables()