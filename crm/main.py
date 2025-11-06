#!/usr/bin/env python3
"""
AAM CRM Service - Phase A Foundation
Central state management for campaigns, leads, proposals, and approvals
"""
import os
import uuid
from datetime import datetime
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncpg
from prometheus_client import Counter, Histogram, generate_latest
from prometheus_client import CONTENT_TYPE_LATEST
from fastapi.responses import Response

from .notifications.notifier import NotificationService

# Metrics
REQUEST_COUNT = Counter('aam_crm_requests_total', 'Total requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('aam_crm_request_duration_seconds', 'Request duration')

app = FastAPI(title="AAM CRM", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global database pool
db_pool: Optional[asyncpg.Pool] = None
notifier: Optional[NotificationService] = None

# Pydantic models
class Lead(BaseModel):
    name: Optional[str] = None
    email: str
    source: str = "unknown"
    utm_json: Dict = {}
    status: str = "new"

class Campaign(BaseModel):
    name: str
    phase: str = "planning"
    start_date: str
    end_date: str
    budget_limit: float
    status: str = "active"

class Proposal(BaseModel):
    agent: str
    campaign_id: str
    type: str
    payload_json: Dict
    est_metrics_json: Dict = {}
    risk_score: float = 0.0

class Approval(BaseModel):
    proposal_id: str
    user_id: str
    action: str  # approve, reject, edit, escalate
    edits_json: Dict = {}
    reason: str = ""

class AgentTaskLog(BaseModel):
    agent: str
    task: str
    payload_json: Dict
    result_json: Dict = {}

@app.on_event("startup")
async def startup():
    global db_pool, notifier
    
    # Initialize Database (only if not in DRY_RUN mode)
    if os.getenv("DRY_RUN") != "true":
        postgres_dsn = os.getenv("POSTGRES_DSN")
        if postgres_dsn:
            try:
                db_pool = await asyncpg.create_pool(postgres_dsn)
                print("✅ Database connected")
            except Exception as e:
                print(f"⚠️ Database connection failed: {e}")
    
    # Initialize notification service
    notifier = NotificationService()
    
    print("✅ CRM service started successfully")

@app.on_event("shutdown")
async def shutdown():
    if db_pool:
        await db_pool.close()

@app.get("/health")
async def health():
    REQUEST_COUNT.labels(method="GET", endpoint="/health").inc()
    return {
        "status": "ok",
        "service": "crm",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "db_connected": db_pool is not None
    }

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

# Campaign endpoints
@app.post("/crm/campaigns")
async def create_campaign(campaign: Campaign):
    REQUEST_COUNT.labels(method="POST", endpoint="/crm/campaigns").inc()
    
    campaign_id = str(uuid.uuid4())
    campaign_data = {
        "id": campaign_id,
        **campaign.dict(),
        "created_at": datetime.utcnow().isoformat()
    }
    
    # In DRY_RUN mode, just return the data
    if os.getenv("DRY_RUN") == "true":
        return campaign_data
    
    # Store in database (if connected)
    if db_pool:
        async with db_pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO campaigns (id, name, phase, start_date, end_date, budget_limit, status, created_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            """, campaign_id, campaign.name, campaign.phase, campaign.start_date, 
                campaign.end_date, campaign.budget_limit, campaign.status, datetime.utcnow())
    
    return campaign_data

@app.get("/crm/campaigns/{campaign_id}/kpis")
async def get_campaign_kpis(campaign_id: str):
    REQUEST_COUNT.labels(method="GET", endpoint="/crm/campaigns/kpis").inc()
    
    # Mock KPIs for now
    mock_kpis = {
        "campaign_id": campaign_id,
        "impressions": 1250,
        "clicks": 62,
        "cost": 620,
        "conversions": 3,
        "cpl": 206.67,
        "ctr": 0.0496,
        "last_updated": datetime.utcnow().isoformat()
    }
    
    return mock_kpis

# Lead endpoints
@app.post("/crm/leads")
async def create_lead(lead: Lead):
    REQUEST_COUNT.labels(method="POST", endpoint="/crm/leads").inc()
    
    lead_id = str(uuid.uuid4())
    # Hash email for privacy (P-1 policy)
    import hashlib
    email_hash = hashlib.sha256(lead.email.encode()).hexdigest()
    
    lead_data = {
        "id": lead_id,
        "name": lead.name,
        "email_hash": f"sha256:{email_hash}",
        "source": lead.source,
        "utm_json": lead.utm_json,
        "status": lead.status,
        "created_at": datetime.utcnow().isoformat()
    }
    
    # In DRY_RUN mode, just return the data
    if os.getenv("DRY_RUN") == "true":
        return lead_data
    
    # Store in database (if connected)
    if db_pool:
        async with db_pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO leads (id, name, email_hash, source, utm_json, status, created_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
            """, lead_id, lead.name, lead_data["email_hash"], lead.source, 
                str(lead.utm_json), lead.status, datetime.utcnow())
    
    return lead_data

# Proposal endpoints
@app.post("/crm/proposals")
async def create_proposal(proposal: Proposal):
    REQUEST_COUNT.labels(method="POST", endpoint="/crm/proposals").inc()
    
    proposal_id = str(uuid.uuid4())
    proposal_data = {
        "id": proposal_id,
        **proposal.dict(),
        "status": "pending",
        "created_at": datetime.utcnow().isoformat()
    }
    
    # In DRY_RUN mode, just return the data
    if os.getenv("DRY_RUN") == "true":
        return proposal_data
    
    # Store in database (if connected)
    if db_pool:
        async with db_pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO proposals (id, agent, campaign_id, type, payload_json, est_metrics_json, risk_score, status, created_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
            """, proposal_id, proposal.agent, proposal.campaign_id, proposal.type,
                str(proposal.payload_json), str(proposal.est_metrics_json), 
                proposal.risk_score, "pending", datetime.utcnow())
    
    # Send notification
    if notifier:
        await notifier.notify_proposal_created(proposal_data)
    
    return proposal_data

@app.get("/crm/proposals")
async def get_proposals(status: Optional[str] = Query(None)):
    REQUEST_COUNT.labels(method="GET", endpoint="/crm/proposals").inc()
    
    # Mock proposals for now
    mock_proposals = [
        {
            "id": "prop-1",
            "agent": "atom_content",
            "campaign_id": "camp-1",
            "type": "blog_post",
            "status": status or "pending",
            "risk_score": 0.2,
            "created_at": datetime.utcnow().isoformat()
        },
        {
            "id": "prop-2", 
            "agent": "atom_ads",
            "campaign_id": "camp-1",
            "type": "google_ads_campaign",
            "status": status or "pending",
            "risk_score": 0.6,
            "created_at": datetime.utcnow().isoformat()
        }
    ]
    
    if status:
        mock_proposals = [p for p in mock_proposals if p["status"] == status]
    
    return mock_proposals

@app.get("/crm/proposals/{proposal_id}")
async def get_proposal(proposal_id: str):
    REQUEST_COUNT.labels(method="GET", endpoint="/crm/proposals/detail").inc()
    
    # Mock proposal detail
    return {
        "id": proposal_id,
        "agent": "atom_ads",
        "campaign_id": "camp-1",
        "type": "google_ads_campaign",
        "payload_json": {
            "campaign_name": "Atom Cloud Launch",
            "budget": 1000,
            "keywords": ["cloud computing", "serverless"],
            "ad_copy": "Build faster with Atom Cloud"
        },
        "est_metrics_json": {
            "impressions": 1000,
            "clicks": 50,
            "cpl": 20
        },
        "risk_score": 0.6,
        "status": "pending",
        "created_at": datetime.utcnow().isoformat()
    }

# Approval endpoints (for Phase C)
@app.post("/crm/proposals/{proposal_id}/decide")
async def decide_proposal(proposal_id: str, approval: Approval):
    REQUEST_COUNT.labels(method="POST", endpoint="/crm/proposals/decide").inc()
    
    approval_id = str(uuid.uuid4())
    approval_data = {
        "id": approval_id,
        "proposal_id": proposal_id,
        **approval.dict(),
        "timestamp": datetime.utcnow().isoformat()
    }
    
    # Update proposal status based on decision
    new_status = "approved" if approval.action == "approve" else approval.action
    
    # Send notification
    if notifier:
        await notifier.notify_decision_made(proposal_id, approval.action, approval.user_id)
    
    # Trigger execution if approved
    if approval.action == "approve":
        await trigger_execution(proposal_id, approval.user_id)
    
    return {
        "approval_id": approval_id,
        "proposal_id": proposal_id,
        "action": approval.action,
        "new_status": new_status,
        "timestamp": approval_data["timestamp"]
    }

# Agent task logging
@app.post("/crm/logs")
async def log_agent_task(log: AgentTaskLog):
    REQUEST_COUNT.labels(method="POST", endpoint="/crm/logs").inc()
    
    log_id = str(uuid.uuid4())
    log_data = {
        "id": log_id,
        **log.dict(),
        "timestamp": datetime.utcnow().isoformat()
    }
    
    return log_data

async def trigger_execution(proposal_id: str, approved_by: str):
    """Trigger execution of approved proposal"""
    execution_url = os.getenv("EXECUTION_API_URL", "http://localhost:8004")
    
    try:
        import aiohttp
        async with aiohttp.ClientSession() as session:
            payload = {
                "proposal_id": proposal_id,
                "approved_by": approved_by,
                "execution_mode": "live" if os.getenv("DRY_RUN") != "true" else "dry_run"
            }
            
            async with session.post(f"{execution_url}/execution/execute", json=payload) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    print(f"✅ Execution triggered: {result.get('execution_id')}")
                else:
                    print(f"⚠️ Execution trigger failed: {resp.status}")
    except Exception as e:
        print(f"⚠️ Failed to trigger execution: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)