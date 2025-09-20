import boto3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

def get_session(profile_name):
    return boto3.Session(profile_name=profile_name)

def get_regions(session):
    ec2_client = session.client('ec2', region_name='us-west-2')
    regions_response = ec2_client.describe_regions()
    return [region['RegionName'] for region in regions_response['Regions']]

def list_vpcs(session, region):
    ec2_client = session.client('ec2', region_name=region)
    response = ec2_client.describe_vpcs()
    vpcs = []
    for vpc in response['Vpcs']:
        vpcs.append({
            'VpcId': vpc['VpcId'],
            'CidrBlock': vpc['CidrBlock'],
            'State': vpc['State']
        })
    return vpcs

def create_vpc(session, region, cidr_block):
    ec2_client = session.client('ec2', region_name=region)
    vpc_response = ec2_client.create_vpc(CidrBlock=cidr_block)
    return vpc_response['Vpc']

@app.route('/', methods=['GET', 'POST'])
def index():
    profile_name = 'myprofile'
    session = get_session(profile_name)
    regions = get_regions(session)
    selected_region = request.form.get('region', regions[0] if regions else '')
    vpcs = []
    message = ''
    if request.method == 'POST':
        if 'list_vpcs' in request.form:
            vpcs = list_vpcs(session, selected_region)
        elif 'create_vpc' in request.form:
            cidr_block = request.form.get('cidr_block')
            if cidr_block:
                new_vpc = create_vpc(session, selected_region, cidr_block)
                message = f"Created new VPC with ID: {new_vpc['VpcId']}, CIDR: {cidr_block}"
                vpcs = list_vpcs(session, selected_region)
    return render_template('index.html', regions=regions, selected_region=selected_region, vpcs=vpcs, message=message)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
