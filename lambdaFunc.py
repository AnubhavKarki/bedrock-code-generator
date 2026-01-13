""" Paste the code below into a lambda function and test it. """

# Libraries
import json
import boto3
import botocore.config
from datetime import datetime

# Function to generate code using Bedrock
def generate_code_using_bedrock(message:str, language:str) -> str:
    prompt_text = f"""
    Human: Write {language} code for the following instructions: {message}
    Assistant:
    """
    try:
        bedrock = boto3.client(
            "bedrock-runtime",
            region_name="ap-southeast-2",
            config=botocore.config.Config(read_timeout=300, retries={"max_attempts": 3})
        )

        response = bedrock.converse_stream(
            modelId="mistral.mixtral-8x7b-instruct-v0:1",
            messages=[{"role": "user", "content": [{"text": f"Write {language} code for: {message}"}]}],
            inferenceConfig={
                "maxTokens": 2048,
                "temperature": 0.1,
                "topP": 0.9,
                "stopSequences": ["\n\nHuman:"]
            }
        )

        code = ""
        for event in response["stream"]:
            if "contentBlockDelta" in event:
                delta = event["contentBlockDelta"]["delta"]
                if "text" in delta:
                    code += delta["text"]

        return code.strip()
    
    except Exception as e:
        print(f"Error: {e}")
        return None

# Function to save code to S3
def save_code_to_s3(code:str, s3_bucket:str, s3_key:str) -> str:
    s3 = boto3.client("s3")
    try:
        s3.put_object(Bucket=s3_bucket, Key=s3_key, Body=code)
        return s3_key
    except Exception as e:
        print(f"Error: {e}")
        return None

EXTENSIONS = {
    "python": "py",
    "javascript": "js",
    "java": "java",
    "csharp": "cs",
    "cpp": "cpp",
    "go": "go",
}

"""
For every lambda function, we need a handler, hence the following:
"""
def lambda_handler(event, context):
    event = json.loads(event["body"])
    message = event["message"]
    language = event["key"]
    print(message, language)

    generated_code = generate_code_using_bedrock(message, language)
    print("Generated Code:\n", generated_code)

    if generated_code:
        ext = EXTENSIONS.get(language.lower(), "txt")
        current_time = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        s3_key = f"code-output/{current_time}.{ext}"
        s3_bucket = 'bedrock-course-bucket-ak'

        save_code_to_s3(generated_code, s3_bucket, s3_key)
        
        return {
            'statusCode': 200,
            'body': json.dumps(f'Code generated and saved to S3: {s3_key}')
        }
    else:
        return {
            'statusCode': 500,
            'body': json.dumps('Error: No code was generated!')
        }