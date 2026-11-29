import boto3

rekognition = boto3.client(
    "rekognition",
    region_name="ap-south-1"
)

response = rekognition.describe_collection(
    CollectionId="smart-vision-students"
)

print("Collection:", response)

