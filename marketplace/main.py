#!/usr/bin/env python3
"""
AAM Marketplace - Phase F
Connector discovery, billing, and multi-tenant isolation
"""
import os
import uuid
from datetime import datetime
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncpg
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response

# Metrics
CONNECTOR_INSTALLS = Counter('aam_connector_installs_total', 'Connector installs', ['connector', 'tenant'])
BILLING_EVENTS = Counter('aam_billing_events_total', 'Billing events', ['event_type', 'tenant'])

app = FastAPI(title="AAM Marketplace", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
db_pool: Optional[asyncpg.Pool] = None

class ConnectorInstall(BaseModel):
    tenant_id: str
    connector_id: str
    config: Dict = {}

class BillingEvent(BaseModel):
    tenant_id: str
    connector_id: str
    event_type: str  # usage, install, subscription
    amount: float
    metadata: Dict = {}

@app.on_event("startup")
async def startup():
    global db_pool
    
    if os.getenv("DRY_RUN") != "true":
        postgres_dsn = os.getenv("POSTGRES_DSN")
        if postgres_dsn:
            db_pool = await asyncpg.create_pool(postgres_dsn)
    
    print("✅ Marketplace started")

@app.on_event("shutdown")
async def shutdown():
    if db_pool:
        await db_pool.close()

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "marketplace",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/marketplace/connectors")
async def list_connectors():
    """List available connectors in marketplace"""
    
    connectors = [
        {
            "id": "google_ads",
            "name": "Google Ads",
            "description": "Create and manage Google Ads campaigns",
            "category": "advertising",
            "pricing": {"model": "usage", "rate": 0.02, "unit": "per_click"},
            "features": ["Campaign creation", "Keyword targeting", "Budget management"],
            "status": "active",
            "version": "1.0.0"
        },
        {
            "id": "meta_ads", 
            "name": "Meta Ads",
            "description": "Facebook and Instagram advertising",
            "category": "advertising",
            "pricing": {"model": "usage", "rate": 0.015, "unit": "per_impression"},
            "features": ["Campaign creation", "Audience targeting", "Creative management"],
            "status": "active",
            "version": "1.0.0"
        },
        {
            "id": "linkedin_organic",
            "name": "LinkedIn Organic",
            "description": "Publish organic content to LinkedIn",
            "category": "social",
            "pricing": {"model": "subscription", "rate": 29.99, "unit": "per_month"},
            "features": ["Post publishing", "Content scheduling", "Analytics"],
            "status": "active",
            "version": "1.0.0"
        },
        {
            "id": "openai",
            "name": "OpenAI GPT",
            "description": "AI-powered content generation",
            "category": "ai",
            "pricing": {"model": "usage", "rate": 0.001, "unit": "per_token"},
            "features": ["Content generation", "SEO optimization", "Multiple variants"],
            "status": "active",
            "version": "1.0.0"
        },
        {
            "id": "brevo",
            "name": "Brevo Email",
            "description": "Email marketing campaigns",
            "category": "email",
            "pricing": {"model": "usage", "rate": 0.001, "unit": "per_email"},
            "features": ["Campaign creation", "Contact management", "Analytics"],
            "status": "active",
            "version": "1.0.0"
        }
    ]
    
    return {"connectors": connectors, "total": len(connectors)}

@app.get("/marketplace/connectors/{connector_id}")
async def get_connector_details(connector_id: str):
    """Get detailed connector information"""
    
    # Mock connector details
    connector_details = {
        "google_ads": {
            "id": "google_ads",
            "name": "Google Ads",
            "description": "Create and manage Google Ads campaigns with advanced targeting",
            "category": "advertising",
            "pricing": {"model": "usage", "rate": 0.02, "unit": "per_click"},
            "features": ["Campaign creation", "Keyword targeting", "Budget management", "Performance tracking"],
            "requirements": ["GOOGLE_ADS_DEVELOPER_TOKEN", "GOOGLE_ADS_CLIENT_ID", "GOOGLE_ADS_CLIENT_SECRET"],
            "documentation": "https://developers.google.com/google-ads/api",
            "support_email": "support@aam.com",
            "status": "active",
            "version": "1.0.0",
            "installs": 1250,
            "rating": 4.8
        }
    }
    
    if connector_id not in connector_details:
        raise HTTPException(status_code=404, detail="Connector not found")
    
    return connector_details[connector_id]

@app.post("/marketplace/install")
async def install_connector(install: ConnectorInstall):
    """Install connector for tenant"""
    
    install_id = str(uuid.uuid4())
    
    # Store installation
    if db_pool:
        async with db_pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO connector_installs (id, tenant_id, connector_id, config, installed_at)
                VALUES ($1, $2, $3, $4, $5)
            """, install_id, install.tenant_id, install.connector_id, 
                str(install.config), datetime.utcnow())
    
    # Record billing event
    billing_event = BillingEvent(
        tenant_id=install.tenant_id,
        connector_id=install.connector_id,
        event_type="install",
        amount=0.0,  # Free install
        metadata={"install_id": install_id}
    )
    
    await record_billing_event(billing_event)
    
    CONNECTOR_INSTALLS.labels(connector=install.connector_id, tenant=install.tenant_id).inc()
    
    return {
        "install_id": install_id,
        "status": "installed",
        "message": f"Connector {install.connector_id} installed for tenant {install.tenant_id}"
    }

@app.get("/marketplace/tenants/{tenant_id}/connectors")
async def get_tenant_connectors(tenant_id: str):
    """Get installed connectors for tenant"""
    
    if not db_pool:
        return {"connectors": [], "total": 0}
    
    async with db_pool.acquire() as conn:
        rows = await conn.fetch("""
            SELECT connector_id, config, installed_at, status
            FROM connector_installs 
            WHERE tenant_id = $1 AND status = 'active'
        """, tenant_id)
        
        connectors = [dict(row) for row in rows]
        
        return {"connectors": connectors, "total": len(connectors)}

@app.post("/marketplace/billing/event")
async def record_billing_event(event: BillingEvent):
    """Record billing event"""
    
    event_id = str(uuid.uuid4())
    
    if db_pool:
        async with db_pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO billing_events (id, tenant_id, connector_id, event_type, amount, metadata, created_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
            """, event_id, event.tenant_id, event.connector_id, event.event_type,
                event.amount, str(event.metadata), datetime.utcnow())
    
    BILLING_EVENTS.labels(event_type=event.event_type, tenant=event.tenant_id).inc()
    
    return {
        "event_id": event_id,
        "status": "recorded",
        "amount": event.amount
    }

@app.get("/marketplace/tenants/{tenant_id}/billing")
async def get_tenant_billing(tenant_id: str):
    """Get billing summary for tenant"""
    
    if not db_pool:
        return {"total_amount": 0, "events": []}
    
    async with db_pool.acquire() as conn:
        # Get total billing
        total_row = await conn.fetchrow("""
            SELECT COALESCE(SUM(amount), 0) as total_amount
            FROM billing_events 
            WHERE tenant_id = $1
        """, tenant_id)
        
        # Get recent events
        event_rows = await conn.fetch("""
            SELECT connector_id, event_type, amount, created_at
            FROM billing_events 
            WHERE tenant_id = $1
            ORDER BY created_at DESC
            LIMIT 50
        """, tenant_id)
        
        return {
            "tenant_id": tenant_id,
            "total_amount": float(total_row["total_amount"]),
            "events": [dict(row) for row in event_rows]
        }

@app.get("/marketplace/stats")
async def get_marketplace_stats():
    """Get marketplace statistics"""
    
    return {
        "total_connectors": 5,
        "active_tenants": 150,
        "total_installs": 1250,
        "categories": {
            "advertising": 2,
            "social": 1,
            "ai": 1,
            "email": 1
        },
        "top_connectors": [
            {"id": "google_ads", "installs": 450},
            {"id": "openai", "installs": 380},
            {"id": "meta_ads", "installs": 220}
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)