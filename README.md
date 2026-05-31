# Execution Lambda - Local + AWS Overview

This folder contains the SAM template and handlers used to execute JavaScript, Python, and Java code in AWS Lambda (local via SAM or deployed to AWS). Code Service invokes these lambdas and expects a uniform JSON response.

## 1. What this folder contains

```
Execution-Lambda/
  template.yaml
  js/handler.js
  python/handler.py
  java/Dockerfile
  java/handler.py
```

- `template.yaml` defines three Lambda functions (JS, Python, Java).
- `js/handler.js` executes Node.js code from the request payload.
- `python/handler.py` executes Python code from the request payload.
- `java/Dockerfile` builds a Lambda container image for Java compilation + execution.
- `java/handler.py` compiles and runs Java (expects `public class Main`).

## 2. Request/Response Contract

### Request payload
```json
{
  "code": "<source code>",
  "language": "java|python|javascript",
  "tagName": "optional label",
  "timeoutMs": 5000
}
```

### Response payload
```json
{
  "status": "COMPLETED|COMPILE_ERROR|RUNTIME_ERROR|FAILED",
  "output": "<stdout/stderr/compile error>",
  "executionTimeMs": 123,
  "memoryUsedMb": 64
}
```

## 3. Local build/run (SAM)

From this folder:

```powershell
sam build --use-container
sam local start-lambda --host 127.0.0.1 --port 3001
```

If you run from a different directory, pass the template path explicitly:

```powershell
sam local start-lambda -t "c:\Work\AirTribe\capstone project\Execution-Lambda\template.yaml" --host 127.0.0.1 --port 3001
```

## 4. Local invoke examples

PowerShell:
```powershell
aws lambda invoke --function-name coderank-exec-js \
  --endpoint-url http://127.0.0.1:3001 \
  --payload '{"code":"console.log(\"Hello from local JS lambda\")","language":"javascript"}' \
  response.json --cli-binary-format raw-in-base64-out

Get-Content response.json
```

## 5. AWS Deploy (Optional)

Deploy the lambdas to AWS using SAM:

```powershell
sam build --use-container
sam deploy --guided --profile coderank --region ap-south-1
```

## 6. Code Service integration

Code Service uses the following environment variables to determine how to invoke lambdas:

```powershell
$env:EXECUTION_MODE="sam-local" # or aws
$env:EXECUTION_SAM_ENDPOINT="http://127.0.0.1:3001"
$env:EXECUTION_AWS_REGION="ap-south-1"
$env:EXECUTION_AWS_PROFILE="coderank"
$env:EXECUTION_LAMBDA_JS="coderank-exec-js"
$env:EXECUTION_LAMBDA_PYTHON="coderank-exec-python"
$env:EXECUTION_LAMBDA_JAVA="coderank-exec-java"
```

## 7. Notes

- Java execution requires `public class Main` in the submitted code.
- Lambda executes untrusted code; keep timeouts and memory limits tight.
- For more detail, see `Code Service/README_EXECUTION_LAMBDA_SETUP.md`.
