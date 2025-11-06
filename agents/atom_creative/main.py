#!/usr/bin/env python3
"""
Atom Creative Agent - Phase B
Generates visual assets, banners, and creative templates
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

app = FastAPI(title="Atom Creative Agent", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

crm_client: Optional[CRMClient] = None

class CreativeProposal(BaseModel):
    campaign_id: str
    creative_type: str = "banner"  # banner, social_card, video_thumbnail
    dimensions: str = "1200x628"
    style: str = "modern"
    color_scheme: str = "blue"
    include_text: bool = True

@app.on_event("startup")
async def startup():
    global crm_client
    crm_url = os.getenv("CRM_API_URL", "http://localhost:8002")
    crm_client = CRMClient(crm_url, rate_limit=10)
    print("✅ Atom Creative Agent started")

@app.get("/health")
async def health():
    return {"status": "ok", "agent": "atom_creative", "timestamp": datetime.utcnow().isoformat()}

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/agent/propose")
async def propose_creative_assets(request: CreativeProposal):
    """Generate creative asset proposal"""
    
    # Mock creative generation (in real implementation would use DALL-E or similar)
    creative_templates = [
        f"mock-creative-{request.creative_type}-1.png",
        f"mock-creative-{request.creative_type}-2.png", 
        f"mock-creative-{request.creative_type}-3.png"
    ]
    
    estimated_metrics = {
        "rendering_cost": 2.0,  # $2 per creative
        "estimated_ctr_boost": 0.15,
        "template_reusability": 0.8
    }
    
    proposal = {
        "agent": "atom_creative",
        "campaign_id": request.campaign_id,
        "type": f"creative_{request.creative_type}",
        "payload_json": {
            "creative_type": request.creative_type,
            "dimensions": request.dimensions,
            "style": request.style,
            "color_scheme": request.color_scheme,
            "templates": creative_templates,
            "include_text": request.include_text
        },
        "est_metrics_json": estimated_metrics,
        "risk_score": 0.1
    }
    
    if crm_client:
        try:
            crm_response = await crm_client.post_proposal(proposal)
            return {"proposal_id": crm_response.get("id"), "status": "submitted"}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    return {"proposal_id": str(uuid.uuid4()), "status": "dry_run", "proposal": proposal}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)