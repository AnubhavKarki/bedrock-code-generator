# AWS Serverless Code-Generation API

A production-ready serverless API that generates code from natural language prompts using **Amazon Bedrock** (Mistral Mixtral 8x7B Instruct), **AWS Lambda**, and **API Gateway**. Supports real-time streaming inference with code storage in **Amazon S3** and comprehensive **CloudWatch** logging.

## Overview

This API accepts a programming task description and target language, invokes Bedrock for streaming code generation, logs the full output, stores the generated code in S3 with timestamped filenames, and returns the result to the client. Built entirely serverless for zero infrastructure management and infinite scalability.

#### NOTE: Replace the values based on your bucket names, lambda function name, and so on...

## Tech Stack

| Service          | Purpose                                      | Notes                                      |
|------------------|----------------------------------------------|--------------------------------------------|
| Amazon Bedrock   | AI code generation via streaming inference   | Mistral Mixtral 8x7B Instruct, on-demand   |
| AWS Lambda       | Core API logic and Bedrock orchestration     | Python 3.12, 15s timeout, custom layer     |
| API Gateway      | HTTP API endpoint                            | REST/HTTP API, CORS enabled                |
| Amazon S3        | Persistent code storage                      | Timestamped objects, public read optional  |
| CloudWatch       | Logging and monitoring                       | Structured logs, full request/response     |
| Postman          | API testing                                  | Pre-configured collection included         |
| Python           | Lambda runtime and boto3 integration         | 3.12 with Bedrock-compatible dependencies  |

## Architecture

```
Client → API Gateway (POST /generate) → Lambda → Bedrock (converse_stream)
                                                      ↓
                                                Streaming Response
                                                      ↓
CloudWatch Logs ← Aggregated Code ← S3 (code-{timestamp}.py)
```

**Key Features:**
- **Streaming inference**: Bedrock `converse_stream` delivers code token-by-token for low latency
- **On-demand model invocation**: No provisioned throughput, pay-per-token
- **Automatic persistence**: All generated code saved to S3 with `code-{timestamp}.{lang}`
- **Full observability**: Request input, streaming chunks, final output logged to CloudWatch

## API Usage

### Endpoint
```
POST https://{api-id}.execute-api.{region}.amazonaws.com/{stage}/generate
```

### Request Format
```json
{
  "message": "Write a Python function to calculate Fibonacci numbers recursively",
  "key": "python"
}
```

**Parameters:**
- `message` (string): Natural language programming task
- `key` (string): Target language (`python`, `javascript`, `java`, etc.)

### Success Response (200)
```json
{
  "status": "success",
  "s3_key": "code-20241201T143022Z-python.py",
  "language": "python",
  "generated_code_preview": "def fibonacci(n):\n    if n <= 1:\n        return n\n    return fibonacci..."
}
```

### Error Response (400/500)
```json
{
  "status": "error",
  "message": "Invalid language key provided",
  "error_type": "ValidationError"
}
```

## Testing

### Postman Collection
1. Import `test.json` into Postman
2. Set `{{base_url}}` environment variable to your API Gateway invoke URL
3. Configure `{{message}}` and `{{language}}` variables
4. Send POST request with `Content-Type: application/json` header

**Headers:**
```
Content-Type: application/json
```

### CloudWatch Logs
View real-time logs in **CloudWatch Logs → Log groups → `/aws/lambda/{function-name}`**:

1. **Request Input**: `INFO Request: {...}`
2. **Streaming Chunks**: `INFO Stream chunk: "def fibonacci(...`
3. **S3 Upload**: `INFO Code saved to s3://{bucket}/code-{timestamp}.py`
4. **Errors**: `ERROR Validation failed: ...`

## AWS Lambda Details

- **Handler**: `lambda_function.lambda_handler`
- **Timeout**: 15 seconds (Bedrock streaming completes in <10s typical)
- **Memory**: 1024 MB (ample for Bedrock streaming + S3 upload)
- **Streaming Output**: All Bedrock chunks printed to CloudWatch for full observability
- **Cold Start**: <500ms typical with custom layer optimization

## AWS Bedrock Configuration

**Model**: `mistral.mixtral-8x7b.instruct-v0:0`

**Invocation**: `boto3.bedrock-runtime.converse_stream()`
- Streaming enabled for real-time token delivery
- On-demand inference (no provisioned throughput)
- System prompt enforces clean, executable code output

## Custom Lambda Layer

**Why Required:**
- Bedrock `boto3`/`botocore` APIs require specific versions not in Lambda runtime
- Default Lambda `boto3` lacks `converse_stream` method

**Layer Creation:**
1. Identified compatible wheels via PyPI: `boto3==1.34.0`, `botocore==1.34.0`
2. Built layer with `pip install -t python/lib/python3.12/site-packages/`
3. Compatible with Python 3.12 runtime and Bedrock region

**Layer ARN**: Deployed as `arn:aws:lambda:{region}:{account}:layer:bedrock-layer:1`

## Repository Structure

```
.
├── lambda_function.py      # Main Lambda handler
├── requirements.txt        # Custom layer dependencies
├── test.json              # Postman collection
├── deploy.sh              # One-click deployment script
├── README.md              # This file
├── .gitignore             # Python/AWS ignores
└── architecture.txt       # Text-based diagram source
```

## Security & Best Practices

- **IAM Least Privilege**: Lambda execution role with Bedrock Invoke, S3 PutObject only
- **No Hard-coded Credentials**: IAM roles exclusively
- **Structured Logging**: JSON-formatted CloudWatch logs
- **Input Validation**: Language whitelist, message length limits
- **CORS Enabled**: API Gateway configured for web client access

## Limitations & Future Improvements

**Current Limitations:**
- Single model (Mistral Mixtral only)
- No authentication (public endpoint)
- 15s Lambda timeout constraint

**Planned Enhancements:**
- Multi-model support (Claude, Llama via model parameter)
- API key authentication
- Rate limiting via API Gateway usage plans
- React/Vue frontend dashboard
- Code execution sandbox (secure eval)
- GitHub integration for direct PR creation

## Deployment

```bash
# Prerequisites: AWS CLI, configured credentials
chmod +x deploy.sh
./deploy.sh

# Outputs API Gateway URL and S3 bucket name
```

## Author
**Anubhav Karki**  
