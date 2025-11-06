#!/usr/bin/env python3
"""
Atom Content Agent - Phase B
Generates blog posts, articles, and SEO-optimized content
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

app = FastAPI(title="Atom Content Agent", version="1.0.0")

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

class ContentProposal(BaseModel):
    campaign_id: str
    type: str = "blog_post"
    topic: str
    length: str = "medium"  # short, medium, long
    target_audience: str = "developers"
    seo_keywords: List[str] = []

@app.on_event("startup")
async def startup():
    global crm_client
    
    crm_url = os.getenv("CRM_API_URL", "http://localhost:8002")
    crm_client = CRMClient(crm_url, rate_limit=10)
    
    print("✅ Atom Content Agent started")

@app.on_event("shutdown")
async def shutdown():
    if crm_client:
        await crm_client.close()

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "agent": "atom_content",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/agent/propose")
async def propose_content(request: ContentProposal):
    """Generate content proposal"""
    with PROPOSE_DURATION.labels(agent="atom_content").time():
        
        # Generate content using mock GPT
        content_result = mock_gpt.generate_content(
            prompt=f"Write a {request.length} {request.type} about {request.topic}",
            content_type="blog_outline",
            topic=request.topic,
            length=request.length,
            product="Atom Cloud"
        )
        
        # Generate variants
        variants = mock_gpt.generate_variants(
            prompt=f"Create {request.type} about {request.topic}",
            content_type="blog_outline",
            count=2,
            topic=request.topic,
            length=request.length
        )
        
        # Estimate performance metrics
        estimated_metrics = {
            "estimated_views": 500 if request.length == "short" else 1000,
            "estimated_engagement": 0.05,
            "estimated_shares": 25,
            "seo_score": 0.8 if request.seo_keywords else 0.6,
            "time_to_publish": "2 hours"
        }
        
        # Calculate risk score
        risk_score = 0.1  # Low risk for content
        if not request.seo_keywords:
            risk_score += 0.1
        if request.length == "long":
            risk_score += 0.1
        
        # Create proposal
        proposal = {
            "agent": "atom_content",
            "campaign_id": request.campaign_id,
            "type": request.type,
            "payload_json": {
                "topic": request.topic,
                "length": request.length,
                "target_audience": request.target_audience,
                "seo_keywords": request.seo_keywords,
                "main_content": content_result["content"],
                "variants": [v["content"] for v in variants],
                "token_estimate": content_result["tokens_used"]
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
                    "agent": "atom_content",
                    "task": "propose_content",
                    "payload_json": request.dict(),
                    "result_json": {"proposal_id": proposal_id, "status": "success"}
                })
                
                PROPOSALS_GENERATED.labels(agent="atom_content", type=request.type).inc()
                
                return {"proposal_id": proposal_id, "status": "submitted"}
                
            except Exception as e:
                # Log error
                await crm_client.post_log({
                    "agent": "atom_content",
                    "task": "propose_content",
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

@app.get("/agent/templates")
async def get_content_templates():
    """Get available content templates"""
    return {
        "blog_post": {
            "lengths": ["short", "medium", "long"],
            "estimated_tokens": {"short": 300, "medium": 800, "long": 1500}
        },
        "article": {
            "lengths": ["medium", "long"],
            "estimated_tokens": {"medium": 1000, "long": 2000}
        },
        "social_post": {
            "platforms": ["linkedin", "twitter", "youtube"],
            "estimated_tokens": {"linkedin": 150, "twitter": 50, "youtube": 100}
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)