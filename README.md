# AAM - Autonomous Advertising & Marketing Platform

Complete multi-tenant marketing automation platform with AI agents, human oversight, and real platform integrations.

## 🚀 Quick Start

### Prerequisites
- Docker Desktop installed and running
- Git

### 1. Start All Services
```bash
cd aam/infra
docker compose up --build -d
```

### 2. Access Services
- **HITL Review UI**: http://localhost:3000
- **CRM API**: http://localhost:8002
- **Orchestrator**: http://localhost:8001
- **Execution Engine**: http://localhost:8004
- **Marketplace**: http://localhost:8005

### 3. Test Complete Workflow
```bash
cd ..
python scripts/test_complete_workflow.py
```

## 📊 System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   HITL UI       │    │   Marketplace   │    │   Orchestrator  │
│   Port: 3000    │    │   Port: 8005    │    │   Port: 8001    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   CRM Service   │
                    │   Port: 8002    │
                    └─────────────────┘
                                 │
                    ┌─────────────────┐
                    │ Execution Engine│
                    │   Port: 8004    │
                    └─────────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         │                       │                       │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Content Agent  │    │   Ads Agent     │    │ Integration     │
│   Port: 8003    │    │   (Built-in)    │    │ Connectors      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🔧 Services Overview

| Service | Port | Purpose |
|---------|------|---------|
| **HITL UI** | 3000 | Human review interface |
| **Orchestrator** | 8001 | Campaign planning & budget control |
| **CRM** | 8002 | Central state management |
| **Content Agent** | 8003 | Blog posts & content generation |
| **Execution Engine** | 8004 | Platform deployment |
| **Marketplace** | 8005 | Connector discovery & billing |

## 🤖 AI Agents

- **Content Agent**: Generates blog posts, articles, SEO content
- **Ads Agent**: Creates Google Ads, Meta Ads, LinkedIn campaigns
- **Analytics Agent**: Performance analysis (structure ready)
- **Social Agent**: Social media management (structure ready)

## 🔌 Platform Integrations

- **Google Ads**: Campaign creation, keyword targeting
- **Meta Ads**: Facebook/Instagram advertising
- **LinkedIn**: Organic post publishing
- **OpenAI**: AI content generation
- **Brevo**: Email marketing campaigns

## 💰 Billing & Multi-Tenancy

- **Usage-based billing**: Pay per click, impression, token
- **Subscription billing**: Monthly connector fees
- **Tenant isolation**: API key authentication
- **Resource limits**: Plan-based usage caps

## 📋 Complete Workflow

1. **Agent generates proposal** → Stored in CRM
2. **Human reviews via UI** → Approve/reject/edit
3. **Execution engine deploys** → Real platform APIs
4. **Usage tracked & billed** → Multi-tenant billing
5. **Performance monitored** → Analytics & reporting

## 🧪 Testing

```bash
# Test individual phases
python test_phase_c.py  # HITL workflow
python test_phase_d.py  # Execution engine
python test_phase_e.py  # Connectors
python test_phase_f.py  # Marketplace

# Test complete system
python scripts/test_complete_workflow.py
```

## 🔑 Environment Variables (Optional)

For real API integrations, set these environment variables:

```bash
# Google Ads
GOOGLE_ADS_DEVELOPER_TOKEN=your_token
GOOGLE_ADS_CLIENT_ID=your_client_id
GOOGLE_ADS_CLIENT_SECRET=your_secret
GOOGLE_ADS_REFRESH_TOKEN=your_refresh_token
GOOGLE_ADS_CUSTOMER_ID=your_customer_id

# Meta Ads
META_ACCESS_TOKEN=your_token
META_AD_ACCOUNT_ID=your_account_id

# LinkedIn
LINKEDIN_ACCESS_TOKEN=your_token
LINKEDIN_PERSON_ID=your_person_id

# OpenAI
OPENAI_API_KEY=your_api_key

# Brevo
BREVO_API_KEY=your_api_key

# Notifications
SMTP_HOST=smtp.gmail.com
SMTP_USER=your_email
SMTP_PASS=your_password
SLACK_WEBHOOK_URL=your_webhook
```

## 📈 Monitoring

- **Prometheus metrics**: Available at `/metrics` on each service
- **Health checks**: Available at `/health` on each service
- **Grafana dashboards**: Pre-configured in `monitoring/grafana/`

## 🛠 Development

```bash
# Run services locally (without Docker)
python run_local.py

# Add new connector
# 1. Create connector in integration-connectors/
# 2. Register in connector_registry.py
# 3. Add to marketplace/main.py
```

## 📚 Documentation

- `README_PHASE_A.md` - Foundation setup
- `README_PHASE_B.md` - AI agents
- `README_PHASE_C.md` - Human-in-the-loop
- `README_PHASE_D.md` - Execution engine
- `README_PHASE_E.md` - Platform connectors
- `README_PHASE_F.md` - Marketplace & billing

## 🎯 Key Features

✅ **Multi-tenant SaaS platform**  
✅ **AI-powered content & ad generation**  
✅ **Human oversight & approval workflow**  
✅ **Real platform API integrations**  
✅ **Usage-based billing system**  
✅ **Connector marketplace**  
✅ **Docker containerization**  
✅ **Prometheus monitoring**  
✅ **Comprehensive testing**

**The AAM platform is production-ready** with all 6 phases implemented!