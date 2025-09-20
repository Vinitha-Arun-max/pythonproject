import boto3
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "supersecretkey"  # Replace with a secure key in production

def get_boto3_session(profile_name=None, access_key=None, secret_key=None, region_name=None):
    if access_key and secret_key:
        return boto3.Session(
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region_name
        )
    elif profile_name:
        return boto3.Session(profile_name=profile_name, region_name=region_name)
    else:
        return boto3.Session(region_name=region_name)

def get_regions(boto3_session):
    ec2_client = boto3_session.client('ec2', region_name='us-west-2')
    regions_response = ec2_client.describe_regions()
    return [region['RegionName'] for region in regions_response['Regions']]

def list_vpcs(boto3_session, region):
    ec2_client = boto3_session.client('ec2', region_name=region)
    response = ec2_client.describe_vpcs()
    vpcs = []
    for vpc in response['Vpcs']:
        vpcs.append({
            'VpcId': vpc['VpcId'],
            'CidrBlock': vpc['CidrBlock'],
            'State': vpc['State']
        })
    return vpcs

def create_vpc(boto3_session, region, cidr_block):
    ec2_client = boto3_session.client('ec2', region_name=region)
    vpc_response = ec2_client.create_vpc(CidrBlock=cidr_block)
    return vpc_response['Vpc']

def delete_vpc(boto3_session, region, vpc_id):
    ec2_client = boto3_session.client('ec2', region_name=region)
    ec2_client.delete_vpc(VpcId=vpc_id)

def create_subnet(boto3_session, region, vpc_id, cidr_block):
    ec2_client = boto3_session.client('ec2', region_name=region)
    subnet_response = ec2_client.create_subnet(VpcId=vpc_id, CidrBlock=cidr_block)
    return subnet_response['Subnet']

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        access_key = request.form.get("access_key")
        secret_key = request.form.get("secret_key")
        region = request.form.get("region")
        profile_name = request.form.get("profile_name")
        # Save credentials in session for later requests
        session["access_key"] = access_key
        session["secret_key"] = secret_key
        session["region"] = region
        session["profile_name"] = profile_name
        return redirect(url_for("dashboard"))
    return render_template("login.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    # Check if credentials are in session
    access_key = session.get("access_key")
    secret_key = session.get("secret_key")
    region = session.get("region")
    profile_name = session.get("profile_name")

    # Redirect to login if missing
    if not ((access_key and secret_key and region) or (profile_name and region)):
        flash("Please login with AWS credentials or profile.")
        return redirect(url_for("login"))

    boto3_session = get_boto3_session(profile_name, access_key, secret_key, region)
    regions = get_regions(boto3_session)
    selected_region = request.form.get("region", region if region else regions[0])
    vpcs = list_vpcs(boto3_session, selected_region)
    message = ""

    if request.method == "POST":
        if 'list_vpcs' in request.form:
            vpcs = list_vpcs(boto3_session, selected_region)
        elif 'create_vpc' in request.form:
            cidr_block = request.form.get('cidr_block')
            if cidr_block:
                new_vpc = create_vpc(boto3_session, selected_region, cidr_block)
                message = f"Created VPC: {new_vpc['VpcId']} ({cidr_block})"
                vpcs = list_vpcs(boto3_session, selected_region)
        elif 'delete_vpc' in request.form:
            vpc_id = request.form.get('vpc_id')
            if vpc_id:
                delete_vpc(boto3_session, selected_region, vpc_id)
                message = f"Deleted VPC: {vpc_id}"
                vpcs = list_vpcs(boto3_session, selected_region)
        elif 'create_subnet' in request.form:
            vpc_id = request.form.get('subnet_vpc_id')
            cidr_block = request.form.get('subnet_cidr_block')
            if vpc_id and cidr_block:
                subnet = create_subnet(boto3_session, selected_region, vpc_id, cidr_block)
                message = f"Created Subnet: {subnet['SubnetId']} in VPC {vpc_id} ({cidr_block})"
                vpcs = list_vpcs(boto3_session, selected_region)
    return render_template("index.html", regions=regions, selected_region=selected_region, vpcs=vpcs, message=message)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
