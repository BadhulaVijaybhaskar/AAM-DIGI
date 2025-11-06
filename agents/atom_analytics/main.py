#!/usr/bin/env python3
"""
Atom Analytics Agent - Phase B/E
Collects metrics, generates insights, and provides forecasting
"""
import os
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from prometheus_client import Counter, Histogram, generate_latest
from prometheus_client import CONTENT_TYPE_LATEST
from fastapi.responses import Response

import sys
sys.path.append('/aam')
from common.http_client import CRMClient

app = FastAPI(title="Atom Analytics Agent", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

crm_client: Optional[CRMClient] = None

@app.on_event("startup")
async def startup():
    global crm_client
    crm_url = os.getenv("CRM_API_URL", "http://localhost:8002")
    crm_client = CRMClient(crm_url, rate_limit=10)
    print("✅ Atom Analytics Agent started")

@app.get("/health")
async def health():
    return {"status": "ok", "agent": "atom_analytics", "timestamp": datetime.utcnow().isoformat()}

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/analytics/digest")
async def get_analytics_digest():
    """Get 24h analytics summary"""
    # Mock analytics data
    return {
        "summary": {
            "total_executions": 12,
            "total_spend": 850.50,
            "total_leads": 23,
            "avg_cpl": 37.0
        },
        "channels": {
            "google_ads": {"spend": 400, "leads": 12, "cpl": 33.33},
            "linkedin": {"spend": 300, "leads": 8, "cpl": 37.50},
            "social": {"spend": 0, "leads": 3, "cpl": 0}
        },
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/analytics/channel/{channel}/kpis")
async def get_channel_kpis(channel: str):
    """Get KPIs for specific channel"""
    mock_kpis = {
        "channel": channel,
        "impressions": 5000,
        "clicks": 250,
        "conversions": 12,
        "spend": 400,
        "ctr": 0.05,
        "cpc": 1.6,
        "cpl": 33.33,
        "last_updated": datetime.utcnow().isoformat()
    }
    return mock_kpis

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)