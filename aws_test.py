import boto3

print("Testing AWS connection...")

sts = boto3.client("sts", region_name="ap-south-1")

response = sts.get_caller_identity()

print("AWS Account:", response["Account"])
print("AWS ARN:", response["Arn"])
print("AWS connection successful!")

