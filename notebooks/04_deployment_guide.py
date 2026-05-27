"""
Production Deployment Guide
Instructions for deploying to production
"""

# ============================================================================
# PRODUCTION DEPLOYMENT GUIDE
# ============================================================================

print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                 FRAUD DETECTION SYSTEM - DEPLOYMENT GUIDE                  ║
╚════════════════════════════════════════════════════════════════════════════╝

CONTENTS:
1. Pre-Deployment Checklist
2. Docker Deployment
3. Cloud Deployment (AWS/GCP/Azure)
4. Security Configuration
5. Monitoring & Logging
6. Scaling & Load Balancing
7. Database Setup
8. Backup & Recovery

""")

# ============================================================================
# 1. PRE-DEPLOYMENT CHECKLIST
# ============================================================================

print("""
┌────────────────────────────────────────────────────────────────────────────┐
│ 1. PRE-DEPLOYMENT CHECKLIST                                                │
└────────────────────────────────────────────────────────────────────────────┘

SECURITY:
  ☐ API key configured in .env
  ☐ HTTPS/TLS certificates obtained
  ☐ CORS origins restricted
  ☐ Secret key changed from default
  ☐ Database credentials secured
  ☐ No sensitive data in logs
  ☐ Dependencies audited for vulnerabilities

TESTING:
  ☐ All tests passing (pytest tests/ -v)
  ☐ Code coverage >85%
  ☐ Performance tests completed
  ☐ Load testing completed
  ☐ Security scanning passed
  ☐ API endpoints tested

CONFIGURATION:
  ☐ .env file configured for production
  ☐ Log level set to INFO (not DEBUG)
  ☐ Database connections pooled
  ☐ Cache configured
  ☐ Email alerts configured
  ☐ Monitoring enabled

DOCUMENTATION:
  ☐ API documentation updated
  ☐ Deployment runbook created
  ☐ Monitoring dashboards created
  ☐ Alert rules configured
  ☐ On-call procedures documented
  ☐ Rollback procedures documented

INFRASTRUCTURE:
  ☐ Load balancer configured
  ☐ Auto-scaling configured
  ☐ Backup schedule created
  ☐ Disaster recovery tested
  ☐ DNS configured
  ☐ SSL certificates installed

""")

# ============================================================================
# 2. DOCKER DEPLOYMENT
# ============================================================================

print("""
┌────────────────────────────────────────────────────────────────────────────┐
│ 2. DOCKER DEPLOYMENT                                                      │
└────────────────────────────────────────────────────────────────────────────┘

BUILD DOCKER IMAGE:
  docker build -t fraud-detection:1.0.0 .

PUSH TO REGISTRY:
  docker tag fraud-detection:1.0.0 registry.example.com/fraud-detection:1.0.0
  docker push registry.example.com/fraud-detection:1.0.0

RUN CONTAINER:
  docker run \\
    -p 8000:8000 \\
    -v ./models:/app/models \\
    -v ./logs:/app/logs \\
    -e API_HOST=0.0.0.0 \\
    -e API_PORT=8000 \\
    -e LOG_LEVEL=INFO \\
    fraud-detection:1.0.0

DOCKER COMPOSE:
  docker-compose up -d

Verify:
  curl http://localhost:8000/health

""")

# ============================================================================
# 3. CLOUD DEPLOYMENT
# ============================================================================

print("""
┌────────────────────────────────────────────────────────────────────────────┐
│ 3. CLOUD DEPLOYMENT                                                        │
└────────────────────────────────────────────────────────────────────────────┘

AWS DEPLOYMENT (EC2 + ECS):
  1. Create EC2 instance (t3.medium or larger)
  2. Install Docker
  3. Create ECR repository
  4. Push image: aws ecr get-login-password | docker login --username AWS...
  5. Create ECS cluster
  6. Create ECS service with load balancer
  7. Configure auto-scaling

  Security Groups:
    - Port 80/443: From Load Balancer
    - Port 8000: From Load Balancer
    - Port 22: From admin IPs only

GCP DEPLOYMENT (Cloud Run):
  gcloud run deploy fraud-detection \\
    --image gcr.io/PROJECT/fraud-detection:1.0.0 \\
    --platform managed \\
    --region us-central1 \\
    --memory 1Gi \\
    --cpu 1 \\
    --allow-unauthenticated

AZURE DEPLOYMENT (Container Instances):
  az container create \\
    --resource-group myResourceGroup \\
    --name fraud-detection \\
    --image myregistry.azurecr.io/fraud-detection:1.0.0 \\
    --cpu 1 --memory 1 \\
    --registry-login-server myregistry.azurecr.io \\
    --registry-username <username> \\
    --registry-password <password> \\
    --port 8000

HEROKU DEPLOYMENT:
  heroku login
  heroku container:push web
  heroku container:release web
  heroku logs --tail

""")

# ============================================================================
# 4. SECURITY CONFIGURATION
# ============================================================================

print("""
┌────────────────────────────────────────────────────────────────────────────┐
│ 4. SECURITY CONFIGURATION                                                  │
└────────────────────────────────────────────────────────────────────────────┘

HTTPS/TLS:
  1. Obtain SSL certificate (Let's Encrypt, AWS Certificate Manager)
  2. Configure in load balancer
  3. Redirect HTTP to HTTPS
  4. Enable HSTS headers

API AUTHENTICATION:
  # In .env:
  API_KEY_REQUIRED=true
  API_KEY=your-secret-api-key-here

  # In code:
  from fastapi import Header, HTTPException
  
  async def verify_api_key(x_api_key: str = Header(...)):
      if x_api_key != settings.security["api_key"]:
          raise HTTPException(status_code=403, detail="Invalid API key")

CORS CONFIGURATION:
  # In .env:
  CORS_ORIGINS=["https://app.example.com", "https://dashboard.example.com"]

DATABASE SECURITY:
  - Use managed databases (RDS, Cloud SQL)
  - Enable encryption at rest
  - Enable encryption in transit (TLS)
  - Use strong passwords (>16 characters)
  - Restrict network access
  - Enable audit logging

SECRETS MANAGEMENT:
  - Use AWS Secrets Manager / Azure Key Vault / GCP Secret Manager
  - Rotate secrets regularly
  - Use IAM roles instead of hardcoded credentials
  - Never commit secrets to version control

MONITORING SECURITY:
  - Enable CloudTrail / Cloud Audit Logs
  - Monitor failed login attempts
  - Alert on suspicious API activity
  - Review logs regularly

""")

# ============================================================================
# 5. MONITORING & LOGGING
# ============================================================================

print("""
┌────────────────────────────────────────────────────────────────────────────┐
│ 5. MONITORING & LOGGING                                                    │
└────────────────────────────────────────────────────────────────────────────┘

LOGGING:
  - Centralized logging: CloudWatch / Stackdriver / ELK
  - Log rotation configured (max 10 files, 10MB each)
  - Structured logging (JSON format)
  - Include request IDs for tracing

METRICS:
  - API response time (p50, p95, p99)
  - Request throughput (req/sec)
  - Error rate (%)
  - Model inference time
  - Database query time
  - Cache hit rate

ALERTING:
  - High error rate (>1%)
  - API response time (>5s)
  - Service down (no response)
  - High memory usage (>80%)
  - Database connection errors
  - Model loading failures

DASHBOARDS:
  - Overview dashboard (Grafana)
  - API metrics dashboard
  - Model performance dashboard
  - Infrastructure dashboard
  - Security dashboard

TOOLS:
  - Prometheus for metrics
  - Grafana for visualization
  - ELK Stack for logs
  - Datadog / New Relic for APM

""")

# ============================================================================
# 6. SCALING & LOAD BALANCING
# ============================================================================

print("""
┌────────────────────────────────────────────────────────────────────────────┐
│ 6. SCALING & LOAD BALANCING                                                │
└────────────────────────────────────────────────────────────────────────────┘

HORIZONTAL SCALING:
  - Deploy multiple API instances behind load balancer
  - Use container orchestration (Kubernetes, ECS, Cloud Run)
  - Auto-scaling based on CPU/Memory/Requests

LOAD BALANCER CONFIGURATION:
  - Round-robin or least-connections algorithm
  - Health checks every 10 seconds
  - Connection draining (30 seconds)
  - Sticky sessions (if needed)

KUBERNETES DEPLOYMENT:
  kubectl create deployment fraud-detection \\
    --image=fraud-detection:1.0.0
  kubectl scale deployment fraud-detection --replicas=3
  kubectl autoscale deployment fraud-detection \\
    --min=2 --max=10 --cpu-percent=70

VERTICAL SCALING:
  - Increase CPU/Memory on single instance
  - Use GPU for model inference (if beneficial)
  - Optimize database queries

""")

# ============================================================================
# 7. DATABASE SETUP
# ============================================================================

print("""
┌────────────────────────────────────────────────────────────────────────────┐
│ 7. DATABASE SETUP (Optional)                                               │
└────────────────────────────────────────────────────────────────────────────┘

POSTGRESQL SETUP:
  # Create database
  createdb fraud_detection
  
  # Create tables
  psql fraud_detection < schema.sql
  
  # Create user
  createuser fraud_user -P
  
  # Grant permissions
  psql fraud_detection -c "GRANT ALL ON SCHEMA public TO fraud_user"

TABLES:
  - predictions: Store prediction results
  - transactions: Transaction history
  - users: User accounts
  - alerts: Fraud alerts
  - audit_logs: Audit trail

CONNECTION POOLING:
  - Use pgbouncer or similar
  - Pool size: (2-4) × CPU cores
  - Timeout: 30 seconds

BACKUP STRATEGY:
  - Daily automated backups
  - Point-in-time recovery enabled
  - Test restore procedures monthly
  - Store backups in different region

""")

# ============================================================================
# 8. BACKUP & RECOVERY
# ============================================================================

print("""
┌────────────────────────────────────────────────────────────────────────────┐
│ 8. BACKUP & RECOVERY                                                       │
└────────────────────────────────────────────────────────────────────────────┘

BACKUP STRATEGY:
  - Full backup: Weekly
  - Incremental backup: Daily
  - Retention: 30 days
  - Location: Different region/account

DATABASE BACKUP:
  pg_dump fraud_detection > backup.sql
  gzip backup.sql
  aws s3 cp backup.sql.gz s3://backups/fraud-detection/

RESTORE PROCEDURE:
  gunzip backup.sql.gz
  psql fraud_detection < backup.sql

MODEL BACKUP:
  - Version control: Git
  - Model registry: MLflow / Model Registry
  - Storage: S3 / GCS / Azure Blob

DISASTER RECOVERY:
  - RTO (Recovery Time Objective): 1 hour
  - RPO (Recovery Point Objective): 1 hour
  - Test recovery monthly
  - Document procedures
  - Automate where possible

""")

# ============================================================================
# DEPLOYMENT COMMANDS SUMMARY
# ============================================================================

print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                          DEPLOYMENT COMMANDS                               ║
╚════════════════════════════════════════════════════════════════════════════╝

LOCAL DEVELOPMENT:
  python run_api.py        # Start API
  python run_dashboard.py  # Start Dashboard

DOCKER:
  docker build -t fraud-detection:1.0.0 .
  docker run -p 8000:8000 fraud-detection:1.0.0

DOCKER COMPOSE:
  docker-compose up -d
  docker-compose logs -f

KUBERNETES:
  kubectl apply -f k8s/deployment.yaml
  kubectl get pods
  kubectl logs -f <pod-name>

AWS:
  aws ecr push <image>
  aws ecs update-service --cluster prod --service api --force-new-deployment

GCP:
  gcloud run deploy fraud-detection --image gcr.io/project/fraud-detection:1.0.0

MONITORING:
  tail -f logs/fraud_detection.log
  curl http://localhost:8000/health
  kubectl top pods

HEALTH CHECKS:
  curl http://localhost:8000/health
  curl http://localhost:8000/api/v1/ready
  
""")

print("\n✅ DEPLOYMENT GUIDE COMPLETE - Review each section carefully before deploying!")
