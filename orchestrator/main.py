#!/usr/bin/env python3
"""
AAM Orchestrator Service - Phase A Foundation
Central planner, policy enforcer, and budget controller
"""
import os
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import redis.asyncio as redis
import asyncpg
from prometheus_client import Counter, Histogram, generate_latest
from prometheus_client import CONTENT_TYPE_LATEST
from fastapi.responses import Response

from .budget_enforcer import BudgetEnforcer
from .policy_loader import PolicyLoader

# Metrics
REQUEST_COUNT = Counter('aam_orchestrator_requests_total', 'Total requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('aam_orchestrator_request_duration_seconds', 'Request duration')
POLICY_LOADED = Counter('aam_policy_loaded', 'Policy loaded', ['mode'])

app = FastAPI(title="AAM Orchestrator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
budget_enforcer: Optional[BudgetEnforcer] = None
policy_loader: Optional[PolicyLoader] = None
redis_client: Optional[redis.Redis] = None
db_pool: Optional[asyncpg.Pool] = None

class CampaignPlan(BaseModel):
    campaign_id: str
    name: str
    budget_limit: float
    start_date: str
    end_date: str
    channels: List[str] = ["social", "ads", "content", "email"]

class BudgetRequest(BaseModel):
    proposal_id: str
    requested_amount: float
    campaign_id: Optional[str] = None

class BudgetAdjustment(BaseModel):
    campaign_id: str
    new_allocations: Dict[str, float]
    reason: str

@app.on_event("startup")
async def startup():
    global budget_enforcer, policy_loader, redis_client, db_pool
    
    # Validate environment
    required_envs = ["POSTGRES_DSN", "REDIS_URL", "POLICY_MODE"]
    missing = [env for env in required_envs if not os.getenv(env)]
    if missing:
        print(f"BLOCKED: Missing envs: {missing}")
        if os.getenv("DRY_RUN") != "true":
            raise RuntimeError(f"Missing required environment variables: {missing}")
    
    # Initialize components
    monthly_cap = float(os.getenv("MONTHLY_BUDGET_CAP", "15000"))
    budget_enforcer = BudgetEnforcer(monthly_cap=monthly_cap)
    
    policy_loader = PolicyLoader()
    policy_status = policy_loader.status()
    POLICY_LOADED.labels(mode=policy_status["mode"]).inc()
    
    # Initialize Redis
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    redis_client = redis.from_url(redis_url)
    
    # Initialize Database
    if os.getenv("DRY_RUN") != "true":
        postgres_dsn = os.getenv("POSTGRES_DSN")
        if postgres_dsn:
            db_pool = await asyncpg.create_pool(postgres_dsn)
    
    print("✅ Orchestrator started successfully")

@app.on_event("shutdown")
async def shutdown():
    if redis_client:
        await redis_client.close()
    if db_pool:
        await db_pool.close()

@app.get("/health")
async def health():
    REQUEST_COUNT.labels(method="GET", endpoint="/health").inc()
    return {
        "status": "ok",
        "service": "orchestrator",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/policy/status")
async def policy_status():
    REQUEST_COUNT.labels(method="GET", endpoint="/policy/status").inc()
    if not policy_loader:
        raise HTTPException(status_code=503, detail="Policy loader not initialized")
    return policy_loader.status()

@app.post("/orchestrator/plan")
async def create_plan(plan: CampaignPlan):
    REQUEST_COUNT.labels(method="POST", endpoint="/orchestrator/plan").inc()
    
    # Validate budget
    if plan.budget_limit > budget_enforcer.monthly_cap:
        raise HTTPException(
            status_code=400, 
            detail=f"Budget {plan.budget_limit} exceeds monthly cap {budget_enforcer.monthly_cap}"
        )
    
    # Create plan
    plan_data = {
        "plan_id": f"plan-{plan.campaign_id}",
        "campaign_id": plan.campaign_id,
        "name": plan.name,
        "budget_limit": plan.budget_limit,
        "daily_cap": plan.budget_limit / 30,  # Simple daily allocation
        "channels": plan.channels,
        "status": "active",
        "created_at": datetime.utcnow().isoformat()
    }
    
    # Store in Redis
    if redis_client:
        await redis_client.setex(
            f"plan:{plan.campaign_id}", 
            86400,  # 24 hours
            str(plan_data)
        )
    
    # Publish event
    if redis_client:
        await redis_client.publish("proposal.created", f"plan:{plan.campaign_id}")
    
    return plan_data

@app.post("/orchestrator/adjust")
async def adjust_allocations(adjustment: BudgetAdjustment):
    REQUEST_COUNT.labels(method="POST", endpoint="/orchestrator/adjust").inc()
    
    # Validate total doesn't exceed budget
    total_allocation = sum(adjustment.new_allocations.values())
    
    # Get current plan (simplified - in real implementation would fetch from DB)
    current_budget = budget_enforcer.monthly_cap
    if total_allocation > current_budget:
        raise HTTPException(
            status_code=400,
            detail=f"Total allocation {total_allocation} exceeds budget {current_budget}"
        )
    
    # Store adjustment
    adjustment_data = {
        "campaign_id": adjustment.campaign_id,
        "allocations": adjustment.new_allocations,
        "reason": adjustment.reason,
        "adjusted_at": datetime.utcnow().isoformat()
    }
    
    if redis_client:
        await redis_client.setex(
            f"adjustment:{adjustment.campaign_id}",
            86400,
            str(adjustment_data)
        )
    
    return {"status": "adjusted", "data": adjustment_data}

@app.get("/orchestrator/status")
async def orchestrator_status():
    REQUEST_COUNT.labels(method="GET", endpoint="/orchestrator/status").inc()
    
    return {
        "service": "orchestrator",
        "status": "running",
        "budget_enforcer": {
            "monthly_cap": budget_enforcer.monthly_cap if budget_enforcer else 0,
            "daily_cap": budget_enforcer.daily_cap if budget_enforcer else 0
        },
        "policy": policy_loader.status() if policy_loader else {"mode": "unknown"},
        "redis_connected": redis_client is not None,
        "db_connected": db_pool is not None,
        "timestamp": datetime.utcnow().isoformat()
    }

@app.post("/budget/request")
async def budget_request(request: BudgetRequest):
    REQUEST_COUNT.labels(method="POST", endpoint="/budget/request").inc()
    
    if not budget_enforcer:
        raise HTTPException(status_code=503, detail="Budget enforcer not initialized")
    
    # Get current spend (simplified - would query from database)
    current_daily_spend = 0  # In real implementation, sum today's approved amounts
    current_monthly_spend = 0  # In real implementation, sum this month's approved amounts
    
    result = budget_enforcer.validate_spend(
        proposal_id=request.proposal_id,
        requested_amount=request.requested_amount,
        current_daily_spend=current_daily_spend,
        current_monthly_spend=current_monthly_spend
    )
    
    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)