import boto3

# Create a session using AWS profile 'myprofile'
session = boto3.Session(profile_name='myprofile')

# List all available AWS regions for EC2
ec2_client_global = session.client('ec2', region_name='us-west-2')  # Default region for listing regions
regions_response = ec2_client_global.describe_regions()
available_regions = [region['RegionName'] for region in regions_response['Regions']]
print("Available AWS Regions:")
for region in available_regions:
    print(region)

# Input for region selection
region = input("Enter AWS region from the above list: ")

# Create a new EC2 client for the selected region
ec2_client = session.client('ec2', region_name=region)

# List all VPCs in the selected region
response = ec2_client.describe_vpcs()
for vpc in response['Vpcs']:
    print(f"VPC ID: {vpc['VpcId']}, CIDR: {vpc['CidrBlock']}, State: {vpc['State']}")
# Create new VPC
cidr_block = input("Enter CIDR block for new VPC (e.g., 10.0.0.0/16): ")
vpc_response = ec2_client.create_vpc(CidrBlock=cidr_block)
new_vpc_id = vpc_response['Vpc']['VpcId']
print(f"Created new VPC with ID: {new_vpc_id}, CIDR: {cidr_block}")
