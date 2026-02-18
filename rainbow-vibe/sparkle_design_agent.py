from strands import tool
import boto3
import json
import base64
import uuid

# Get current AWS region
session = boto3.Session()
region = session.region_name

bedrock_client = boto3.client('bedrock-runtime', region_name=region)
s3_client = boto3.client('s3', region_name=region)
img_model_id = "amazon.nova-canvas-v1:0"

# S3 bucket for generated images
S3_BUCKET = {TODO}

@tool
def image_generator(description: str) -> str:
    """Generate an image using Amazon Nova Canvas and upload to S3"""
    body = {
        "taskType": "TEXT_IMAGE",
        "textToImageParams": {
            "text": description
        },
        "imageGenerationConfig": {
            {TODO}
        }
    }
    
    response = bedrock_client.invoke_model(
        modelId=img_model_id,
        body=json.dumps(body)
    )
    
    result = json.loads(response['body'].read())
    image_data = base64.b64decode(result['images'][0])
    
    # Generate unique filename
    image_key = f"generated-images/{uuid.uuid4()}.png"
    
    # Upload to S3
    s3_client.put_object(
        Bucket=S3_BUCKET,
        Key=image_key,
        Body=image_data,
        ContentType='image/png'
    )
    
    s3_url = f"https://{S3_BUCKET}.s3.{region}.amazonaws.com/{image_key}"
    return f"Image uploaded to S3: {s3_url}"
