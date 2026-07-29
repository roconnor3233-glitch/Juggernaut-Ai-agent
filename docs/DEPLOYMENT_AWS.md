# AWS Deployment Guide - Juggernaut AI Agent

This guide covers deploying the Juggernaut AI Agent system to AWS using ECS, RDS, and ElastiCache.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         AWS Cloud                            │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                    VPC                                │  │
│  │                                                       │  │
│  │  ┌─────────────┐      ┌──────────────┐             │  │
│  │  │   ALB       │─────▶│  ECS Fargate │             │  │
│  │  │ (Port 443)  │      │   Backend    │             │  │
│  │  └─────────────┘      │   Frontend   │             │  │
│  │         │              └──────────────┘             │  │
│  │         │                      │                     │  │
│  │         │              ┌───────┴────────┐           │  │
│  │         │              │                 │           │  │
│  │         │         ┌────▼────┐     ┌─────▼─────┐    │  │
│  │         │         │   RDS   │     │ElastiCache│    │  │
│  │         │         │PostgreSQL│    │   Redis   │    │  │
│  │         │         └─────────┘     └───────────┘    │  │
│  │         │                                           │  │
│  │  ┌──────▼──────┐                                   │  │
│  │  │ CloudFront  │                                   │  │
│  │  │     CDN     │                                   │  │
│  │  └─────────────┘                                   │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │   Secrets    │  │  CloudWatch  │  │      S3      │    │
│  │   Manager    │  │   Logging    │  │   Storage    │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

---

## Prerequisites

1. **AWS Account** with appropriate permissions
2. **AWS CLI** installed and configured
3. **Docker** installed locally
4. **Terraform** (optional, for infrastructure as code)
5. **Domain name** (optional, for custom domain)

---

## Step 1: Prepare AWS Environment

### 1.1 Create VPC and Subnets

```bash
# Create VPC
aws ec2 create-vpc \
  --cidr-block 10.0.0.0/16 \
  --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=juggernaut-vpc}]'

# Create public subnets (for ALB)
aws ec2 create-subnet \
  --vpc-id <vpc-id> \
  --cidr-block 10.0.1.0/24 \
  --availability-zone us-east-1a

aws ec2 create-subnet \
  --vpc-id <vpc-id> \
  --cidr-block 10.0.2.0/24 \
  --availability-zone us-east-1b

# Create private subnets (for ECS, RDS, Redis)
aws ec2 create-subnet \
  --vpc-id <vpc-id> \
  --cidr-block 10.0.10.0/24 \
  --availability-zone us-east-1a

aws ec2 create-subnet \
  --vpc-id <vpc-id> \
  --cidr-block 10.0.11.0/24 \
  --availability-zone us-east-1b
```

### 1.2 Create Security Groups

```bash
# ALB Security Group
aws ec2 create-security-group \
  --group-name juggernaut-alb-sg \
  --description "Security group for ALB" \
  --vpc-id <vpc-id>

# Allow HTTPS
aws ec2 authorize-security-group-ingress \
  --group-id <alb-sg-id> \
  --protocol tcp \
  --port 443 \
  --cidr 0.0.0.0/0

# ECS Security Group
aws ec2 create-security-group \
  --group-name juggernaut-ecs-sg \
  --description "Security group for ECS tasks" \
  --vpc-id <vpc-id>

# Allow traffic from ALB
aws ec2 authorize-security-group-ingress \
  --group-id <ecs-sg-id> \
  --protocol tcp \
  --port 8000 \
  --source-group <alb-sg-id>

# RDS Security Group
aws ec2 create-security-group \
  --group-name juggernaut-rds-sg \
  --description "Security group for RDS" \
  --vpc-id <vpc-id>

# Allow PostgreSQL from ECS
aws ec2 authorize-security-group-ingress \
  --group-id <rds-sg-id> \
  --protocol tcp \
  --port 5432 \
  --source-group <ecs-sg-id>
```

---

## Step 2: Set Up Database (RDS)

### 2.1 Create RDS PostgreSQL Instance

```bash
aws rds create-db-instance \
  --db-instance-identifier juggernaut-db \
  --db-instance-class db.t3.medium \
  --engine postgres \
  --engine-version 15.4 \
  --master-username juggernaut \
  --master-user-password <secure-password> \
  --allocated-storage 100 \
  --storage-type gp3 \
  --vpc-security-group-ids <rds-sg-id> \
  --db-subnet-group-name <subnet-group-name> \
  --backup-retention-period 7 \
  --preferred-backup-window "03:00-04:00" \
  --preferred-maintenance-window "mon:04:00-mon:05:00" \
  --multi-az \
  --publicly-accessible false \
  --tags Key=Name,Value=juggernaut-db
```

### 2.2 Create Database

```bash
# Connect to RDS instance
psql -h <rds-endpoint> -U juggernaut -d postgres

# Create database
CREATE DATABASE juggernaut_db;
```

---

## Step 3: Set Up Redis (ElastiCache)

```bash
aws elasticache create-cache-cluster \
  --cache-cluster-id juggernaut-redis \
  --cache-node-type cache.t3.medium \
  --engine redis \
  --engine-version 7.0 \
  --num-cache-nodes 1 \
  --cache-subnet-group-name <subnet-group-name> \
  --security-group-ids <redis-sg-id> \
  --tags Key=Name,Value=juggernaut-redis
```

---

## Step 4: Store Secrets (Secrets Manager)

```bash
# Store Anthropic API key
aws secretsmanager create-secret \
  --name juggernaut/anthropic-api-key \
  --secret-string "<your-anthropic-api-key>"

# Store database credentials
aws secretsmanager create-secret \
  --name juggernaut/database-credentials \
  --secret-string '{"username":"juggernaut","password":"<db-password>","host":"<rds-endpoint>","port":"5432","database":"juggernaut_db"}'

# Store other API keys
aws secretsmanager create-secret \
  --name juggernaut/api-keys \
  --secret-string '{"espn":"<key>","sports_reference":"<key>","crunchbase":"<key>"}'
```

---

## Step 5: Build and Push Docker Images

### 5.1 Create ECR Repositories

```bash
# Backend repository
aws ecr create-repository \
  --repository-name juggernaut/backend \
  --image-scanning-configuration scanOnPush=true

# Frontend repository
aws ecr create-repository \
  --repository-name juggernaut/frontend \
  --image-scanning-configuration scanOnPush=true
```

### 5.2 Build and Push Images

```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build backend
cd backend
docker build -t juggernaut/backend:latest .
docker tag juggernaut/backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/juggernaut/backend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/juggernaut/backend:latest

# Build frontend
cd ../frontend
docker build -t juggernaut/frontend:latest .
docker tag juggernaut/frontend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/juggernaut/frontend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/juggernaut/frontend:latest
```

---

## Step 6: Create ECS Cluster and Services

### 6.1 Create ECS Cluster

```bash
aws ecs create-cluster \
  --cluster-name juggernaut-cluster \
  --capacity-providers FARGATE FARGATE_SPOT \
  --default-capacity-provider-strategy \
    capacityProvider=FARGATE,weight=1 \
    capacityProvider=FARGATE_SPOT,weight=4
```

### 6.2 Create Task Definitions

**Backend Task Definition** (`backend-task-def.json`):
```json
{
  "family": "juggernaut-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "executionRoleArn": "arn:aws:iam::<account-id>:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::<account-id>:role/ecsTaskRole",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/juggernaut/backend:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {"name": "APP_ENV", "value": "production"},
        {"name": "DATABASE_URL", "value": "postgresql://juggernaut:<password>@<rds-endpoint>:5432/juggernaut_db"},
        {"name": "REDIS_URL", "value": "redis://<elasticache-endpoint>:6379/0"}
      ],
      "secrets": [
        {
          "name": "ANTHROPIC_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:<account-id>:secret:juggernaut/anthropic-api-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/juggernaut-backend",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

Register task definition:
```bash
aws ecs register-task-definition --cli-input-json file://backend-task-def.json
```

### 6.3 Create Application Load Balancer

```bash
# Create ALB
aws elbv2 create-load-balancer \
  --name juggernaut-alb \
  --subnets <public-subnet-1> <public-subnet-2> \
  --security-groups <alb-sg-id> \
  --scheme internet-facing \
  --type application

# Create target group
aws elbv2 create-target-group \
  --name juggernaut-backend-tg \
  --protocol HTTP \
  --port 8000 \
  --vpc-id <vpc-id> \
  --target-type ip \
  --health-check-path /health \
  --health-check-interval-seconds 30

# Create listener
aws elbv2 create-listener \
  --load-balancer-arn <alb-arn> \
  --protocol HTTPS \
  --port 443 \
  --certificates CertificateArn=<acm-certificate-arn> \
  --default-actions Type=forward,TargetGroupArn=<target-group-arn>
```

### 6.4 Create ECS Service

```bash
aws ecs create-service \
  --cluster juggernaut-cluster \
  --service-name juggernaut-backend \
  --task-definition juggernaut-backend \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[<private-subnet-1>,<private-subnet-2>],securityGroups=[<ecs-sg-id>],assignPublicIp=DISABLED}" \
  --load-balancers targetGroupArn=<target-group-arn>,containerName=backend,containerPort=8000 \
  --health-check-grace-period-seconds 60
```

---

## Step 7: Set Up Auto Scaling

```bash
# Register scalable target
aws application-autoscaling register-scalable-target \
  --service-namespace ecs \
  --resource-id service/juggernaut-cluster/juggernaut-backend \
  --scalable-dimension ecs:service:DesiredCount \
  --min-capacity 2 \
  --max-capacity 10

# Create scaling policy
aws application-autoscaling put-scaling-policy \
  --service-namespace ecs \
  --resource-id service/juggernaut-cluster/juggernaut-backend \
  --scalable-dimension ecs:service:DesiredCount \
  --policy-name cpu-scaling \
  --policy-type TargetTrackingScaling \
  --target-tracking-scaling-policy-configuration file://scaling-policy.json
```

**scaling-policy.json**:
```json
{
  "TargetValue": 70.0,
  "PredefinedMetricSpecification": {
    "PredefinedMetricType": "ECSServiceAverageCPUUtilization"
  },
  "ScaleInCooldown": 300,
  "ScaleOutCooldown": 60
}
```

---

## Step 8: Set Up CloudWatch Monitoring

```bash
# Create log groups
aws logs create-log-group --log-group-name /ecs/juggernaut-backend
aws logs create-log-group --log-group-name /ecs/juggernaut-frontend

# Create CloudWatch alarms
aws cloudwatch put-metric-alarm \
  --alarm-name juggernaut-high-cpu \
  --alarm-description "Alert when CPU exceeds 80%" \
  --metric-name CPUUtilization \
  --namespace AWS/ECS \
  --statistic Average \
  --period 300 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold \
  --evaluation-periods 2
```

---

## Step 9: Set Up CI/CD (GitHub Actions)

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to AWS

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v2
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: us-east-1
      
      - name: Login to Amazon ECR
        id: login-ecr
        uses: aws-actions/amazon-ecr-login@v1
      
      - name: Build and push backend
        env:
          ECR_REGISTRY: ${{ steps.login-ecr.outputs.registry }}
          ECR_REPOSITORY: juggernaut/backend
          IMAGE_TAG: ${{ github.sha }}
        run: |
          docker build -t $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG ./backend
          docker push $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG
      
      - name: Update ECS service
        run: |
          aws ecs update-service \
            --cluster juggernaut-cluster \
            --service juggernaut-backend \
            --force-new-deployment
```

---

## Step 10: Post-Deployment Tasks

### 10.1 Run Database Migrations

```bash
# Connect to ECS task
aws ecs execute-command \
  --cluster juggernaut-cluster \
  --task <task-id> \
  --container backend \
  --interactive \
  --command "/bin/bash"

# Inside container
alembic upgrade head
```

### 10.2 Verify Deployment

```bash
# Check service status
aws ecs describe-services \
  --cluster juggernaut-cluster \
  --services juggernaut-backend

# Check logs
aws logs tail /ecs/juggernaut-backend --follow

# Test API
curl https://<alb-dns-name>/health
curl https://<alb-dns-name>/api/v1/dashboard/metrics
```

---

## Cost Optimization

1. **Use Fargate Spot** for non-critical workloads (70% cost savings)
2. **Enable RDS Auto Scaling** for storage
3. **Use CloudFront** for static assets
4. **Set up S3 lifecycle policies** for old data
5. **Use Reserved Instances** for predictable workloads

### Estimated Monthly Costs

- **ECS Fargate** (2 tasks): ~$50-100
- **RDS PostgreSQL** (db.t3.medium): ~$100-150
- **ElastiCache Redis** (cache.t3.medium): ~$50-75
- **ALB**: ~$20-30
- **Data Transfer**: ~$20-50
- **CloudWatch**: ~$10-20

**Total**: ~$250-425/month

---

## Troubleshooting

### Service Won't Start
```bash
# Check task logs
aws logs tail /ecs/juggernaut-backend --follow

# Check task stopped reason
aws ecs describe-tasks --cluster juggernaut-cluster --tasks <task-id>
```

### Database Connection Issues
```bash
# Test from ECS task
aws ecs execute-command --cluster juggernaut-cluster --task <task-id> --container backend --interactive --command "/bin/bash"
psql -h <rds-endpoint> -U juggernaut -d juggernaut_db
```

### High Costs
```bash
# Check cost explorer
aws ce get-cost-and-usage --time-period Start=2024-01-01,End=2024-01-31 --granularity MONTHLY --metrics BlendedCost
```

---

## Security Best Practices

1. ✅ Use Secrets Manager for sensitive data
2. ✅ Enable encryption at rest (RDS, S3)
3. ✅ Enable encryption in transit (HTTPS, TLS)
4. ✅ Use private subnets for ECS tasks
5. ✅ Enable VPC Flow Logs
6. ✅ Use IAM roles with least privilege
7. ✅ Enable CloudTrail for audit logging
8. ✅ Regular security patches and updates

---

## Backup and Disaster Recovery

### Automated Backups
- RDS: 7-day retention, daily snapshots
- S3: Versioning enabled
- ECS: Task definitions versioned

### Disaster Recovery Plan
1. Multi-AZ deployment for high availability
2. Cross-region replication for critical data
3. Regular backup testing
4. Documented recovery procedures

---

## Next Steps

1. Set up custom domain with Route 53
2. Configure CloudFront CDN
3. Implement WAF rules
4. Set up monitoring dashboards
5. Configure alerting (SNS, PagerDuty)

---

For GCP deployment, see `DEPLOYMENT_GCP.md`