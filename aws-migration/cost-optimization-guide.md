# MindMate AWS Cost Optimization Guide
## Maximizing Your $50 Promotional Credits

### 📊 **Projected Monthly Costs**

| Service | Configuration | Monthly Cost | Free Tier Benefit |
|---------|---------------|--------------|-------------------|
| **App Runner** | 0.25 vCPU, 0.5GB RAM | $8-12 | None |
| **DynamoDB** | On-demand, <25GB | $2-5 | 25GB free storage |
| **S3** | Static assets | $1-2 | 5GB free storage |
| **CloudFront** | CDN | $1-3 | 1TB free data transfer |
| **CloudWatch** | Basic monitoring | $2-4 | 10 custom metrics free |
| **API Gateway** | REST API | $3-5 | 1M requests free |
| **Total Estimated** | | **$17-31/month** | **Fits in $50 budget** |

### 🎯 **Cost Optimization Strategies**

#### **1. Leverage Free Tier Maximum**
```bash
# DynamoDB Free Tier
- 25 GB storage (enough for 100K+ conversations)
- 25 RCU/WCU (handles moderate traffic)
- Point-in-time recovery included

# S3 Free Tier
- 5 GB storage (plenty for static assets)
- 20,000 GET requests
- 2,000 PUT requests

# CloudFront Free Tier
- 1 TB data transfer out
- 10,000,000 HTTP requests
```

#### **2. App Runner Optimization**
```yaml
# Minimal but sufficient configuration
InstanceConfiguration:
  Cpu: "0.25 vCPU"      # $0.007/hour = ~$5/month
  Memory: "0.5 GB"      # $0.0008/GB/hour = ~$0.30/month
  
AutoScaling:
  MinSize: 0            # Scale to zero when no traffic
  MaxSize: 3            # Prevent runaway costs
```

#### **3. DynamoDB Cost Control**
```python
# Implement TTL for automatic cleanup
ttl_timestamp = int(time.time()) + (30 * 24 * 60 * 60)  # 30 days

# Use efficient queries
table.query(
    KeyConditionExpression='session_id = :sid',
    Limit=10,  # Limit results to control RCU usage
    ScanIndexForward=False  # Get latest first
)
```

#### **4. Monitoring & Alerts**
```bash
# Set up billing alerts
aws budgets create-budget \
    --account-id YOUR_ACCOUNT_ID \
    --budget '{
        "BudgetName": "MindMate-Monthly-Budget",
        "BudgetLimit": {
            "Amount": "40",
            "Unit": "USD"
        },
        "TimeUnit": "MONTHLY",
        "BudgetType": "COST"
    }'
```

### 💡 **Advanced Cost Savings**

#### **Phase 2: Replace Gemini with AWS Bedrock**
```python
# Bedrock pricing is more predictable
# Claude Instant: $0.80/1K input tokens, $2.40/1K output tokens
# Estimated: $10-15/month for moderate usage vs Gemini's variable pricing

import boto3

bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')

def generate_response(prompt):
    response = bedrock.invoke_model(
        modelId='anthropic.claude-instant-v1',
        body=json.dumps({
            'prompt': prompt,
            'max_tokens_to_sample': 300,
            'temperature': 0.7
        })
    )
    return json.loads(response['body'].read())
```

#### **Phase 3: Implement RAG with OpenSearch**
```yaml
# OpenSearch Serverless for vector storage
# Estimated cost: $5-10/month
# Better context retention = fewer API calls = cost savings

OpenSearchCollection:
  Type: AWS::OpenSearchServerless::Collection
  Properties:
    Name: mindmate-vectors
    Type: VECTORSEARCH
```

### 📈 **Scaling Strategy Within Budget**

#### **Month 1-2: Basic Setup ($15-20/month)**
- App Runner + DynamoDB + S3/CloudFront
- Gemini API integration
- Basic monitoring

#### **Month 3-4: Enhanced Features ($25-35/month)**
- Migrate to AWS Bedrock
- Add API Gateway for rate limiting
- Enhanced monitoring and alerts

#### **Month 5-6: Advanced AI ($35-45/month)**
- Implement RAG with OpenSearch
- Add conversation analytics
- Performance optimization

### 🔧 **Implementation Checklist**

#### **Week 1: Infrastructure Setup**
- [ ] Deploy CloudFormation stack
- [ ] Set up DynamoDB table
- [ ] Configure S3 bucket and CloudFront
- [ ] Create App Runner service

#### **Week 2: Application Migration**
- [ ] Update code for AWS services
- [ ] Test DynamoDB integration
- [ ] Deploy to App Runner
- [ ] Configure environment variables

#### **Week 3: Optimization**
- [ ] Set up CloudWatch monitoring
- [ ] Configure billing alerts
- [ ] Test auto-scaling
- [ ] Performance tuning

#### **Week 4: Enhancement**
- [ ] Add API Gateway
- [ ] Implement caching strategies
- [ ] Security hardening
- [ ] Documentation

### 💰 **Budget Breakdown by Month**

```
Month 1: $18 (Infrastructure + Basic App)
Month 2: $22 (Optimizations + Monitoring)
Month 3: $28 (Bedrock Migration)
Month 4: $32 (Enhanced Features)
Month 5: $38 (RAG Implementation)
Month 6: $42 (Full Feature Set)

Total 6-month cost: ~$180
Your $50 credits cover: 2.5-3 months
Additional cost: $130 over 6 months = ~$22/month
```

### 🚨 **Cost Alerts & Monitoring**

```bash
# Essential CloudWatch alarms
aws cloudwatch put-metric-alarm \
    --alarm-name "MindMate-High-DynamoDB-Usage" \
    --alarm-description "Alert when DynamoDB usage is high" \
    --metric-name ConsumedReadCapacityUnits \
    --namespace AWS/DynamoDB \
    --statistic Sum \
    --period 300 \
    --threshold 80 \
    --comparison-operator GreaterThanThreshold
```

### 🎯 **Success Metrics**

- **Performance**: <2s response time
- **Availability**: >99.5% uptime
- **Cost**: <$30/month after credits
- **Scalability**: Handle 1000+ daily users
- **Security**: WAF protection, encrypted data

This plan ensures your MindMate AI runs efficiently on AWS while maximizing your $50 promotional credits and maintaining predictable costs as you scale.