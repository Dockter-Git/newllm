#!/bin/bash

# MindMate AWS Deployment Script
# Usage: ./deploy-script.sh [environment]

set -e

ENVIRONMENT=${1:-prod}
APP_NAME="mindmate-ai"
REGION="us-east-1"
STACK_NAME="${APP_NAME}-infrastructure-${ENVIRONMENT}"

echo "🚀 Deploying MindMate to AWS..."
echo "Environment: $ENVIRONMENT"
echo "Region: $REGION"

# Check AWS CLI
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI not found. Please install it first."
    exit 1
fi

# Check if logged in
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ Not logged into AWS. Run 'aws configure' first."
    exit 1
fi

echo "✅ AWS CLI configured"

# Deploy CloudFormation stack
echo "📦 Deploying infrastructure..."
aws cloudformation deploy \
    --template-file cloudformation-template.yaml \
    --stack-name $STACK_NAME \
    --parameter-overrides \
        AppName=$APP_NAME \
        Environment=$ENVIRONMENT \
    --capabilities CAPABILITY_NAMED_IAM \
    --region $REGION

if [ $? -eq 0 ]; then
    echo "✅ Infrastructure deployed successfully"
else
    echo "❌ Infrastructure deployment failed"
    exit 1
fi

# Get outputs
echo "📋 Getting stack outputs..."
DYNAMODB_TABLE=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --region $REGION \
    --query 'Stacks[0].Outputs[?OutputKey==`DynamoDBTableName`].OutputValue' \
    --output text)

S3_BUCKET=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --region $REGION \
    --query 'Stacks[0].Outputs[?OutputKey==`S3BucketName`].OutputValue' \
    --output text)

APPRUNNER_ROLE=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --region $REGION \
    --query 'Stacks[0].Outputs[?OutputKey==`AppRunnerRoleArn`].OutputValue' \
    --output text)

echo "✅ DynamoDB Table: $DYNAMODB_TABLE"
echo "✅ S3 Bucket: $S3_BUCKET"
echo "✅ App Runner Role: $APPRUNNER_ROLE"

# Create App Runner service configuration
echo "🏃 Creating App Runner service..."
cat > apprunner-service.json << EOF
{
    "ServiceName": "${APP_NAME}-service-${ENVIRONMENT}",
    "SourceConfiguration": {
        "AutoDeploymentsEnabled": true,
        "CodeRepository": {
            "RepositoryUrl": "https://github.com/YOUR_USERNAME/MindMateRAGG",
            "SourceCodeVersion": {
                "Type": "BRANCH",
                "Value": "main"
            },
            "CodeConfiguration": {
                "ConfigurationSource": "REPOSITORY"
            }
        }
    },
    "InstanceConfiguration": {
        "Cpu": "0.25 vCPU",
        "Memory": "0.5 GB",
        "InstanceRoleArn": "$APPRUNNER_ROLE"
    },
    "HealthCheckConfiguration": {
        "Protocol": "HTTP",
        "Path": "/health",
        "Interval": 10,
        "Timeout": 5,
        "HealthyThreshold": 1,
        "UnhealthyThreshold": 5
    },
    "Tags": [
        {
            "Key": "Application",
            "Value": "$APP_NAME"
        },
        {
            "Key": "Environment",
            "Value": "$ENVIRONMENT"
        }
    ]
}
EOF

echo "📝 App Runner configuration created"
echo ""
echo "🎉 Deployment completed!"
echo ""
echo "Next steps:"
echo "1. Push your code to GitHub repository"
echo "2. Create App Runner service using AWS Console or CLI"
echo "3. Set environment variables in App Runner:"
echo "   - DYNAMODB_TABLE_NAME=$DYNAMODB_TABLE"
echo "   - AWS_REGION=$REGION"
echo "   - SECRET_KEY=your_secret_key"
echo "   - GEMINI_API_KEY=your_gemini_key"
echo ""
echo "💰 Estimated monthly cost: $15-25 (well within your $50 budget)"