#!/usr/bin/env python3
"""
Atom Ads Agent - Phase B
Generates Google Ads, Meta Ads, and LinkedIn campaign proposals
"""
import os
import uuid
from datetime import datetime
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
from common.mock_gpt import MockGPT

# Metrics
PROPOSE_DURATION = Histogram('aam_agent_propose_duration_seconds', 
                            'Time spent generating proposals', ['agent'])
PROPOSALS_GENERATED = Counter('aam_proposals_generated_total', 
                             'Total proposals generated', ['agent', 'type'])

app = FastAPI(title="Atom Ads Agent", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
crm_client: Optional[CRMClient] = None
mock_gpt: MockGPT = MockGPT()

class AdsProposal(BaseModel):
    campaign_id: str
    platform: str = "google_ads"  # google_ads, meta_ads, linkedin_ads
    campaign_type: str = "search"  # search, display, video
    budget: float
    target_audience: str = "developers"
    keywords: List[str] = []
    geo_targeting: List[str] = ["US", "CA", "UK"]

@app.on_event("startup")
async def startup():
    global crm_client
    
    crm_url = os.getenv("CRM_API_URL", "http://localhost:8002")
    crm_client = CRMClient(crm_url, rate_limit=10)
    
    print("✅ Atom Ads Agent started")

@app.on_event("shutdown")
async def shutdown():
    if crm_client:
        await crm_client.close()

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "agent": "atom_ads",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/agent/propose")
async def propose_ads_campaign(request: AdsProposal):
    """Generate ads campaign proposal"""
    with PROPOSE_DURATION.labels(agent="atom_ads").time():
        
        # Generate ad copy using mock GPT
        ad_copy = mock_gpt.generate_content(
            prompt=f"Create {request.platform} {request.campaign_type} ad for {request.target_audience}",
            content_type="ad_copy",
            product="Atom Cloud",
            benefit="deploy faster",
            cta="Start free trial"
        )
        
        # Generate multiple ad variants
        ad_variants = mock_gpt.generate_variants(
            prompt=f"Create {request.campaign_type} ads for {request.target_audience}",
            content_type="ad_copy",
            count=3,
            product="Atom Cloud",
            benefit="scale effortlessly"
        )
        
        # Calculate estimated metrics based on platform and budget
        base_cpc = {"google_ads": 2.5, "meta_ads": 1.8, "linkedin_ads": 5.2}.get(request.platform, 2.5)
        estimated_clicks = int(request.budget / base_cpc)
        estimated_impressions = estimated_clicks * 20  # Assume 5% CTR
        
        estimated_metrics = {
            "estimated_impressions": estimated_impressions,
            "estimated_clicks": estimated_clicks,
            "estimated_cpc": base_cpc,
            "estimated_ctr": 0.05,
            "estimated_conversions": max(1, int(estimated_clicks * 0.02)),
            "estimated_cpl": request.budget / max(1, int(estimated_clicks * 0.02)),
            "daily_budget": request.budget / 30
        }
        
        # Calculate risk score
        risk_score = 0.3  # Medium risk for paid ads
        if request.budget > 1000:
            risk_score += 0.2
        if not request.keywords and request.campaign_type == "search":
            risk_score += 0.2
        if request.platform == "meta_ads":
            risk_score += 0.1  # Higher policy risk
        
        # Create proposal
        proposal = {
            "agent": "atom_ads",
            "campaign_id": request.campaign_id,
            "type": f"{request.platform}_campaign",
            "payload_json": {
                "platform": request.platform,
                "campaign_type": request.campaign_type,
                "budget": request.budget,
                "daily_budget": request.budget / 30,
                "target_audience": request.target_audience,
                "keywords": request.keywords,
                "geo_targeting": request.geo_targeting,
                "ad_copy": ad_copy["content"],
                "ad_variants": [v["content"] for v in ad_variants],
                "bid_strategy": "maximize_clicks" if request.budget < 500 else "target_cpa"
            },
            "est_metrics_json": estimated_metrics,
            "risk_score": min(risk_score, 1.0)
        }
        
        # Submit to CRM
        if crm_client:
            try:
                crm_response = await crm_client.post_proposal(proposal)
                proposal_id = crm_response.get("id")
                
                # Log the task
                await crm_client.post_log({
                    "agent": "atom_ads",
                    "task": "propose_ads_campaign",
                    "payload_json": request.dict(),
                    "result_json": {"proposal_id": proposal_id, "status": "success"}
                })
                
                PROPOSALS_GENERATED.labels(agent="atom_ads", type=request.platform).inc()
                
                return {"proposal_id": proposal_id, "status": "submitted"}
                
            except Exception as e:
                # Log error
                await crm_client.post_log({
                    "agent": "atom_ads",
                    "task": "propose_ads_campaign",
                    "payload_json": request.dict(),
                    "result_json": {"error": str(e), "status": "failed"}
                })
                raise HTTPException(status_code=500, detail=f"Failed to submit proposal: {e}")
        
        # DRY_RUN mode - return proposal directly
        return {
            "proposal_id": str(uuid.uuid4()),
            "status": "dry_run",
            "proposal": proposal
        }

@app.get("/agent/platforms")
async def get_supported_platforms():
    """Get supported advertising platforms"""
    return {
        "google_ads": {
            "campaign_types": ["search", "display", "video", "shopping"],
            "min_budget": 100,
            "avg_cpc": 2.5
        },
        "meta_ads": {
            "campaign_types": ["awareness", "traffic", "conversions", "video_views"],
            "min_budget": 50,
            "avg_cpc": 1.8
        },
        "linkedin_ads": {
            "campaign_types": ["sponsored_content", "message_ads", "text_ads"],
            "min_budget": 200,
            "avg_cpc": 5.2
        },
        "x_ads": {
            "campaign_types": ["promoted_tweets", "website_clicks", "app_installs"],
            "min_budget": 75,
            "avg_cpc": 3.1
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)